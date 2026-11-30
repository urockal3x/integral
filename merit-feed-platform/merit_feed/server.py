from dataclasses import asdict
from datetime import datetime, timedelta, timezone
from typing import Dict, List, Optional

try:
    from fastapi import FastAPI, HTTPException
    from pydantic import BaseModel
except ImportError:  # Allows running core pipeline tests without FastAPI installed
    FastAPI = None
    BaseModel = object

from .models import (
    ActionProbabilities,
    AlgorithmWeights,
    AuthorProfile,
    Pick,
    PostCandidate,
    TopicROIRecord,
)
from .pipeline import ForYouCandidatePipeline
from .sources import ThunderInNetworkSource, PhoenixSimClustersSource
from .hydrators import TopicClassifierHydrator, MarketROIOracleHydrator
from .filters import AgeAndDedupFilter
from .scorers import PhoenixEngagementScorer, TopicMarketROIScorer, PostScoringAdjuster


def build_demo_state():
    authors: Dict[str, AuthorProfile] = {
        "a_macro": AuthorProfile(
            author_id="a_macro",
            handle="@RatesOracle",
            display_name="Elena Vance (Macro)",
            followers=18400,
            topic_rois={
                "Macro & Fed": TopicROIRecord("Macro & Fed", prediction_roi=0.64, prediction_trades=42, stock_alpha=0.31, stock_trades=28, brier_score=0.14),
                "Energy & Commodities": TopicROIRecord("Energy & Commodities", prediction_roi=0.12, prediction_trades=11, stock_alpha=0.05, stock_trades=9, brier_score=0.21),
            },
        ),
        "a_ai": AuthorProfile(
            author_id="a_ai",
            handle="@SiliconAlpha",
            display_name="Marcus Chen",
            followers=12200,
            topic_rois={
                "AI & Semis": TopicROIRecord("AI & Semis", prediction_roi=0.78, prediction_trades=35, stock_alpha=0.92, stock_trades=44, brier_score=0.12),
                "Biotech": TopicROIRecord("Biotech", prediction_roi=-0.28, prediction_trades=14, stock_alpha=-0.19, stock_trades=12, brier_score=0.31),
            },
        ),
        "a_hype": AuthorProfile(
            author_id="a_hype",
            handle="@ViralCallsDaily",
            display_name="Viral Calls",
            followers=215000,
            topic_rois={
                "AI & Semis": TopicROIRecord("AI & Semis", prediction_roi=-0.34, prediction_trades=29, stock_alpha=-0.27, stock_trades=33, brier_score=0.34),
                "Crypto & DeFi": TopicROIRecord("Crypto & DeFi", prediction_roi=-0.41, prediction_trades=24, stock_alpha=-0.22, stock_trades=18, brier_score=0.36),
            },
        ),
    }
    posts: List[PostCandidate] = [
        PostCandidate(
            post_id="p1",
            author_id="a_ai",
            text="TSMC CoWoS packaging capacity checks point to another beat in HBM3e inference demand next quarter.",
            age_hours=2.4,
            source="",
            explicit_topic="AI & Semis",
            actions=ActionProbabilities(0.08, 0.04, 0.02, 0.03, 0.03, 0.04, 0.14, 0.002, 0.0001),
            pick=Pick(
                market="Polymarket: TSMC beats Q4 revenue guidance",
                side="Yes",
                price_at_post="64¢",
                thesis="CoWoS capacity checks and HBM3e orders point to upside the market isn't pricing in.",
                posted_at=datetime.now(timezone.utc) - timedelta(hours=2.4),
            ),
        ),
        PostCandidate(
            post_id="p2",
            author_id="a_hype",
            text="NVDA to $500 by Friday!! Guaranteed 10x AI breakout, don't miss out!!",
            age_hours=1.5,
            source="",
            explicit_topic="AI & Semis",
            actions=ActionProbabilities(0.18, 0.06, 0.01, 0.05, 0.02, 0.02, 0.06, 0.012, 0.001),
        ),
        PostCandidate(
            post_id="p3",
            author_id="a_ai",
            text="Hot take on Phase 3 GLP-1 oral trial readouts next month — looks like an easy double.",
            age_hours=3.0,
            source="",
            explicit_topic="Biotech",
            actions=ActionProbabilities(0.07, 0.03, 0.01, 0.02, 0.01, 0.02, 0.08, 0.004, 0.0002),
        ),
    ]
    return authors, posts


if FastAPI is not None:
    app = FastAPI(title="MeritFeed Home Mixer API", version="1.0.0")
    AUTHORS, POSTS = build_demo_state()
    WEIGHTS = AlgorithmWeights()

    class PickRequest(BaseModel):
        market: str
        side: str
        price_at_post: str
        thesis: str
        live: bool = False  # posted after the event started; graded at the live price

    class CreatePostRequest(BaseModel):
        author_id: str
        text: str
        explicit_topic: Optional[str] = None
        pick: Optional[PickRequest] = None  # omit for ordinary posts and live commentary

    @app.get("/api/for-you")
    def get_for_you(viewer_id: str = "viewer_1", top_k: int = 20):
        pipeline = ForYouCandidatePipeline(
            sources=[ThunderInNetworkSource(POSTS), PhoenixSimClustersSource(POSTS)],
            hydrators=[TopicClassifierHydrator(), MarketROIOracleHydrator(AUTHORS)],
            filters=[AgeAndDedupFilter()],
            scorers=[PhoenixEngagementScorer(), TopicMarketROIScorer(), PostScoringAdjuster()],
        )
        ranked = pipeline.run(viewer_id=viewer_id, following_ids={"a_macro"}, weights=WEIGHTS, top_k=top_k)
        return {"count": len(ranked), "posts": [asdict(p) for p in ranked]}

    @app.post("/api/posts")
    def create_post(req: CreatePostRequest):
        pick = None
        if req.pick is not None:
            try:
                # posted_at is always set here by the server, never by the client, so picks can't be backdated.
                pick = Pick(
                    market=req.pick.market,
                    side=req.pick.side,
                    price_at_post=req.pick.price_at_post,
                    thesis=req.pick.thesis,
                    live=req.pick.live,
                    posted_at=datetime.now(timezone.utc),
                )
            except ValueError as e:
                raise HTTPException(status_code=422, detail=str(e))
        post = PostCandidate(
            post_id=f"p_{len(POSTS) + 1}",
            author_id=req.author_id,
            text=req.text,
            age_hours=0.1,
            source="",
            explicit_topic=req.explicit_topic,
            actions=ActionProbabilities(0.06, 0.03, 0.015, 0.02, 0.02, 0.03, 0.12, 0.002, 0.0001),
            pick=pick,
        )
        POSTS.append(post)
        return {"status": "created", "post_id": post.post_id}
