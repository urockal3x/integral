from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Dict, List, Optional


MIN_THESIS_CHARS = 20


@dataclass
class TopicROIRecord:
    """Verified Prediction & Stock Market ROI for a single (author, topic) pair."""
    topic: str
    prediction_roi: float  # e.g., 0.42 for +42% ROI on resolved Polymarket/Kalshi markets
    prediction_trades: int
    stock_alpha: float     # e.g., 0.28 for +28% alpha vs benchmark in topic-aligned equities
    stock_trades: int
    # Calibration on resolved prediction markets: lower is better (0.0 = perfect, 0.25 = coin flip).
    # None means no calibration data yet, so ranking ignores it instead of assuming a value.
    brier_score: Optional[float] = None


@dataclass(frozen=True)
class Pick:
    """
    A graded prediction attached to a post. Ordinary posts (including live commentary)
    don't need one. A pick is locked when posted: it's frozen, timestamped by the server,
    and graded at the price quoted at that moment, so live picks are allowed but can't be backdated.
    """
    market: str          # e.g. "Kalshi: Fed holds rates at March FOMC"
    side: str            # e.g. "No", "Chiefs -3.5", "Long NVDA"
    price_at_post: str   # exactly as quoted when posted, e.g. "22¢", "-110", "$912.40"
    thesis: str          # required written reasoning
    posted_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    live: bool = False   # True if posted after the event started (graded at the live price)

    def __post_init__(self):
        if not self.market.strip() or not self.side.strip() or not self.price_at_post.strip():
            raise ValueError("A pick needs a market, a side, and the price at the time of posting.")
        if len(self.thesis.strip()) < MIN_THESIS_CHARS:
            raise ValueError(f"A pick needs a written thesis of at least {MIN_THESIS_CHARS} characters.")


@dataclass
class AuthorProfile:
    author_id: str
    handle: str
    display_name: str
    followers: int
    verified_brokerage: bool = True
    verified_prediction_wallet: bool = True
    topic_rois: Dict[str, TopicROIRecord] = field(default_factory=dict)


@dataclass
class ActionProbabilities:
    """Outputs of the Phoenix multi-action transformer model."""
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
    source: str  # "thunder_in_network" or "phoenix_simclusters_oon"
    explicit_topic: Optional[str] = None
    detected_topic: Optional[str] = None
    in_network: bool = True
    actions: Optional[ActionProbabilities] = None
    author: Optional[AuthorProfile] = None
    topic_roi: Optional[TopicROIRecord] = None
    pick: Optional[Pick] = None
    sample_size: int = 0        # verified resolved trades behind this author's topic record
    confidence: float = 0.0     # n / (n + k) shrinkage weight applied to that record
    base_score: float = 0.0
    roi_multiplier: float = 1.0
    diversity_factor: float = 1.0
    oon_factor: float = 1.0
    final_score: float = 0.0
    estimated_reach: int = 0
    is_filtered: bool = False
    filter_reason: Optional[str] = None
    trace: List[str] = field(default_factory=list)


@dataclass
class AlgorithmWeights:
    """Configurable weights mirroring home-mixer/params/param.rs + ROI extensions."""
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
    calibration_weight: float = 0.30     # Brier-score skill, so ranking rewards skill and not just profit
    roi_boost_strength: float = 1.8
    topic_match_strictness: float = 1.0  # 1.0 = zero cross-topic spillover
    shrinkage_k: int = 10                # Bayesian sample-size shrinkage constant
    oon_discount: float = 0.75
    oon_breakthrough_multiplier: float = 1.6
    author_diversity_decay: float = 0.65
    max_age_hours: float = 48.0
