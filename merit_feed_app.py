"""
MeritFeed — Single-File Topic-Tied Market ROI Recommendation Platform
Built on the open-source architecture of xai-org/x-algorithm & twitter/the-algorithm:
  - Sources: ThunderInNetworkSource + PhoenixSimClustersSource
  - Hydrators: TopicClassifierHydrator + MarketROIOracleHydrator (linked trading accounts)
  - Filters: AgeAndDedupFilter (48h cutoff)
  - Scorers: PhoenixEngagementScorer -> TopicMarketROIScorer -> PostScoringAdjuster

Run CLI demo & self-tests:
    python3 merit_feed_app.py

Run FastAPI server (optional, requires `pip install fastapi uvicorn`):
    uvicorn merit_feed_app:app --reload --port 8000
"""

from collections import defaultdict
from dataclasses import asdict, dataclass, field
from typing import Dict, List, Optional

try:
    from fastapi import FastAPI
    from pydantic import BaseModel
except ImportError:
    FastAPI = None
    BaseModel = object


# ---------------------------------------------------------------------------
# 1. Data Models
# ---------------------------------------------------------------------------

@dataclass
class LinkedAccount:
    venue: str       # e.g., "Polymarket", "Kalshi", "Interactive Brokers", "Charles Schwab"
    kind: str        # "Prediction" or "Equities"
    ref: str         # Wallet address or masked brokerage account ID
    status: str      # e.g., "On-Chain Verified", "Plaid Read-Only"


@dataclass
class TopicROIRecord:
    topic: str
    prediction_roi: float
    prediction_trades: int
    stock_alpha: float
    stock_trades: int
    brier_score: float = 0.20


@dataclass
class AuthorProfile:
    author_id: str
    handle: str
    display_name: str
    followers: int
    linked_accounts: List[LinkedAccount] = field(default_factory=list)
    topic_rois: Dict[str, TopicROIRecord] = field(default_factory=dict)


@dataclass
class ActionProbabilities:
    p_like: float
    p_reply: float
    p_mutual_reply: float
    p_repost: float
    p_quote: float
    p_copy_link: float
    p_dwell_2m: float
    p_not_interested: float
    p_report: float


@dataclass
class PostCandidate:
    post_id: str
    author_id: str
    text: str
    age_hours: float
    explicit_topic: Optional[str] = None
    detected_topic: Optional[str] = None
    source: str = ""
    in_network: bool = True
    actions: Optional[ActionProbabilities] = None
    author: Optional[AuthorProfile] = None
    topic_roi: Optional[TopicROIRecord] = None
    base_score: float = 0.0
    roi_multiplier: float = 1.0
    diversity_factor: float = 1.0
    oon_factor: float = 1.0
    final_score: float = 0.0
    estimated_reach: int = 0
    is_filtered: bool = False


@dataclass
class AlgorithmWeights:
    # Base Phoenix action weights (home-mixer/params/param.rs)
    w_like: float = 0.5
    w_reply: float = 13.5
    w_mutual_reply: float = 15.0
    w_repost: float = 2.0
    w_quote: float = 8.0
    w_copy_link: float = 14.0
    w_dwell_2m: float = 3.5
    w_not_interested: float = -37.0
    w_report: float = -234.0
    # Topic-Tied Market ROI parameters
    prediction_roi_weight: float = 0.55
    stock_alpha_weight: float = 0.45
    roi_boost_strength: float = 1.8
    topic_match_strictness: float = 1.0  # 1.0 = zero cross-topic ROI spillover
    shrinkage_k: int = 10
    oon_discount: float = 0.75
    oon_breakthrough_multiplier: float = 1.6
    author_diversity_decay: float = 0.65
    max_age_hours: float = 48.0


# ---------------------------------------------------------------------------
# 2. Pipeline Stages (candidate-pipeline / home-mixer)
# ---------------------------------------------------------------------------

TOPIC_KEYWORDS: Dict[str, List[str]] = {
    "Macro & Fed": ["fed", "fomc", "cpi", "inflation", "yield", "treasury", "rates", "powell"],
    "AI & Semis": ["gpu", "nvda", "nvidia", "tsmc", "hbm", "llm", "inference", "ai", "compute"],
    "Crypto & DeFi": ["btc", "eth", "sol", "defi", "staking", "on-chain", "etf", "rollup"],
    "Biotech": ["fda", "phase 3", "trial", "glp-1", "biotech", "pdufa", "oncology"],
    "Energy & Commodities": ["oil", "wti", "brent", "uranium", "copper", "lng", "solar", "opec"],
}


def _clamp(val: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, val))


def run_for_you_pipeline(
    posts: List[PostCandidate],
    authors: Dict[str, AuthorProfile],
    following_ids: set[str],
    weights: AlgorithmWeights = AlgorithmWeights(),
    top_k: int = 50,
) -> List[PostCandidate]:
    # Stage 1: Candidate Sourcing (Thunder In-Network + Phoenix/SimClusters OON)
    candidates: List[PostCandidate] = []
    seen_ids = set()
    for p in posts:
        if p.post_id in seen_ids:
            continue
        seen_ids.add(p.post_id)

        # Stage 2: 48-hour Age Filter
        if p.age_hours > weights.max_age_hours:
            p.is_filtered = True
            continue

        p.in_network = p.author_id in following_ids
        p.source = "thunder_in_network" if p.in_network else "phoenix_simclusters_oon"

        # Stage 3: Topic Classification + Linked Market ROI Hydration
        if p.explicit_topic and p.explicit_topic in TOPIC_KEYWORDS:
            p.detected_topic = p.explicit_topic
        else:
            text_l = p.text.lower()
            p.detected_topic = max(
                TOPIC_KEYWORDS.keys(),
                key=lambda t: sum(1 for kw in TOPIC_KEYWORDS[t] if kw in text_l),
            )

        p.author = authors.get(p.author_id)
        p.topic_roi = p.author.topic_rois.get(p.detected_topic) if p.author else None

        # Stage 4: Phoenix Multi-Action Engagement Score
        a = p.actions
        if a:
            raw = (
                a.p_like * weights.w_like
                + a.p_reply * weights.w_reply
                + a.p_mutual_reply * weights.w_mutual_reply
                + a.p_repost * weights.w_repost
                + a.p_quote * weights.w_quote
                + a.p_copy_link * weights.w_copy_link
                + a.p_dwell_2m * weights.w_dwell_2m
                + a.p_not_interested * weights.w_not_interested
                + a.p_report * weights.w_report
            )
            p.base_score = max(0.1, raw)
        else:
            p.base_score = 1.0

        # Stage 5: Topic-Tied Market ROI Multiplier (with Bayesian shrinkage)
        if p.topic_roi is not None:
            n_total = p.topic_roi.prediction_trades + p.topic_roi.stock_trades
            conf = n_total / (n_total + max(1, weights.shrinkage_k))
            w_sum = max(1e-6, weights.prediction_roi_weight + weights.stock_alpha_weight)
            topic_blended = (
                _clamp(p.topic_roi.prediction_roi, -0.80, 2.50) * weights.prediction_roi_weight
                + _clamp(p.topic_roi.stock_alpha, -0.80, 2.50) * weights.stock_alpha_weight
            ) / w_sum
        else:
            conf = 0.0
            topic_blended = 0.0

        global_roi = 0.0
        if p.author and p.author.topic_rois and weights.topic_match_strictness < 1.0:
            w_sum = max(1e-6, weights.prediction_roi_weight + weights.stock_alpha_weight)
            vals = [
                (
                    _clamp(r.prediction_roi, -0.80, 2.50) * weights.prediction_roi_weight
                    + _clamp(r.stock_alpha, -0.80, 2.50) * weights.stock_alpha_weight
                ) / w_sum
                for r in p.author.topic_rois.values()
            ]
            global_roi = sum(vals) / len(vals)

        effective_roi = (
            weights.topic_match_strictness * (conf * topic_blended)
            + (1.0 - weights.topic_match_strictness) * global_roi
        )
        p.roi_multiplier = _clamp(1.0 + effective_roi * weights.roi_boost_strength, 0.15, 4.0)
        p.final_score = p.base_score * p.roi_multiplier
        candidates.append(p)

    # Stage 6: Author Diversity Decay & Out-of-Network Adjustment
    candidates.sort(key=lambda c: c.final_score, reverse=True)
    author_counts: Dict[str, int] = defaultdict(int)
    for c in candidates:
        idx = author_counts[c.author_id]
        author_counts[c.author_id] += 1
        c.diversity_factor = weights.author_diversity_decay ** idx
        c.oon_factor = (
            1.0
            if (c.in_network or c.roi_multiplier >= weights.oon_breakthrough_multiplier)
            else weights.oon_discount
        )
        c.final_score = c.final_score * c.diversity_factor * c.oon_factor
        followers = c.author.followers if c.author else 1000
        c.estimated_reach = int(max(120, (c.final_score ** 1.35) * 420 + (followers * 0.18 * c.roi_multiplier)))

    candidates.sort(key=lambda c: c.final_score, reverse=True)
    return candidates[:top_k]


# ---------------------------------------------------------------------------
# 3. Demo State & Optional FastAPI Server
# ---------------------------------------------------------------------------

def build_demo_state():
    authors: Dict[str, AuthorProfile] = {
        "a_ai": AuthorProfile(
            author_id="a_ai",
            handle="@SiliconAlpha",
            display_name="Marcus Chen",
            followers=14200,
            linked_accounts=[
                LinkedAccount("Polymarket", "Prediction", "0x7a4f...e92b", "On-Chain Verified"),
                LinkedAccount("Interactive Brokers", "Equities", "IBKR ••4910", "Plaid Read-Only"),
            ],
            topic_rois={
                "AI & Semis": TopicROIRecord("AI & Semis", 0.78, 35, 0.92, 44, 0.12),
                "Biotech": TopicROIRecord("Biotech", -0.28, 14, -0.19, 12, 0.31),
            },
        ),
        "a_macro": AuthorProfile(
            author_id="a_macro",
            handle="@RatesOracle",
            display_name="Elena Vance",
            followers=21500,
            linked_accounts=[
                LinkedAccount("Kalshi", "Prediction", "API #K-8821", "OAuth Verified"),
                LinkedAccount("Charles Schwab", "Equities", "SCHW ••1042", "Plaid Read-Only"),
            ],
            topic_rois={
                "Macro & Fed": TopicROIRecord("Macro & Fed", 0.64, 42, 0.31, 28, 0.14),
            },
        ),
        "a_hype": AuthorProfile(
            author_id="a_hype",
            handle="@ViralCallsDaily",
            display_name="Viral Calls",
            followers=215000,
            linked_accounts=[
                LinkedAccount("Polymarket", "Prediction", "0x09af...11d7", "On-Chain Verified"),
                LinkedAccount("Robinhood", "Equities", "RH ••7731", "Plaid Read-Only"),
            ],
            topic_rois={
                "AI & Semis": TopicROIRecord("AI & Semis", -0.34, 29, -0.27, 33, 0.34),
            },
        ),
    }
    posts: List[PostCandidate] = [
        PostCandidate(
            "p1", "a_ai",
            "TSMC CoWoS packaging capacity checks point to another beat in HBM3e inference demand next quarter.",
            age_hours=2.4, explicit_topic="AI & Semis",
            actions=ActionProbabilities(0.08, 0.04, 0.02, 0.03, 0.03, 0.04, 0.14, 0.002, 0.0001),
        ),
        PostCandidate(
            "p2", "a_hype",
            "NVDA to $500 by Friday!! Guaranteed 10x AI breakout, smash like if you're holding!!",
            age_hours=1.5, explicit_topic="AI & Semis",
            actions=ActionProbabilities(0.19, 0.06, 0.005, 0.05, 0.02, 0.01, 0.04, 0.015, 0.001),
        ),
        PostCandidate(
            "p3", "a_macro",
            "Kalshi FOMC hold odds at 78% underprice core services disinflation in Q1.",
            age_hours=3.1, explicit_topic="Macro & Fed",
            actions=ActionProbabilities(0.07, 0.035, 0.02, 0.025, 0.025, 0.035, 0.13, 0.002, 0.0001),
        ),
        PostCandidate(
            "p4", "a_ai",
            "Hot take on Phase 3 GLP-1 oral trial readouts next month — looks like an easy double.",
            age_hours=3.8, explicit_topic="Biotech",
            actions=ActionProbabilities(0.07, 0.03, 0.01, 0.02, 0.01, 0.02, 0.08, 0.004, 0.0002),
        ),
    ]
    return authors, posts


if FastAPI is not None:
    app = FastAPI(title="MeritFeed Single-File API", version="1.0.0")
    AUTHORS, POSTS = build_demo_state()
    WEIGHTS = AlgorithmWeights()

    class CreatePostRequest(BaseModel):
        author_id: str
        text: str
        explicit_topic: Optional[str] = None

    @app.get("/api/for-you")
    def get_for_you(top_k: int = 20):
        ranked = run_for_you_pipeline(POSTS, AUTHORS, following_ids={"a_macro"}, weights=WEIGHTS, top_k=top_k)
        return {"count": len(ranked), "posts": [asdict(p) for p in ranked]}

    @app.post("/api/posts")
    def create_post(req: CreatePostRequest):
        post = PostCandidate(
            post_id=f"p_{len(POSTS) + 1}",
            author_id=req.author_id,
            text=req.text,
            age_hours=0.1,
            explicit_topic=req.explicit_topic,
            actions=ActionProbabilities(0.08, 0.04, 0.02, 0.03, 0.03, 0.04, 0.14, 0.002, 0.0001),
        )
        POSTS.append(post)
        return {"status": "created", "post_id": post.post_id}


if __name__ == "__main__":
    demo_authors, demo_posts = build_demo_state()
    ranked = run_for_you_pipeline(demo_posts, demo_authors, following_ids={"a_macro"})

    assert ranked[0].post_id == "p1", "High-ROI AI specialist must rank #1"
    assert ranked[-1].post_id == "p2", "Negative-ROI engagement bait must be suppressed"
    by_id = {p.post_id: p for p in ranked}
    assert by_id["p1"].roi_multiplier > 2.0 and by_id["p4"].roi_multiplier < 1.0, "Cross-topic isolation failed"

    print("=== MeritFeed For You Ranking ===")
    for i, p in enumerate(ranked, 1):
        venues = " + ".join(acc.venue for acc in p.author.linked_accounts)
        print(
            f"#{i} | {p.author.handle:<16} | {p.detected_topic:<12} | "
            f"ROI Mult: {p.roi_multiplier:.2f}x | Reach: {p.estimated_reach:>6,} | [{venues}]"
        )