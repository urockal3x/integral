from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class TopicROIRecord:
    """Verified Prediction & Stock Market ROI for a single (author, topic) pair."""
    topic: str
    prediction_roi: float  # e.g., 0.42 for +42% ROI on resolved Polymarket/Kalshi markets
    prediction_trades: int
    stock_alpha: float     # e.g., 0.28 for +28% alpha vs benchmark in topic-aligned equities
    stock_trades: int
    brier_score: float = 0.20  # lower is better (0.0 = perfect, 0.25 = coin flip)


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
    roi_boost_strength: float = 1.8
    topic_match_strictness: float = 1.0  # 1.0 = zero cross-topic spillover
    shrinkage_k: int = 10                # Bayesian sample-size shrinkage constant
    oon_discount: float = 0.75
    oon_breakthrough_multiplier: float = 1.6
    author_diversity_decay: float = 0.65
    max_age_hours: float = 48.0
