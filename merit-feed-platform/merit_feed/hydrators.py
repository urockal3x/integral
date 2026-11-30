from typing import Dict, List
from .models import PostCandidate, AuthorProfile


TOPIC_KEYWORDS: Dict[str, List[str]] = {
    "Macro & Fed": ["fed", "fomc", "cpi", "inflation", "yield", "treasury", "rates", "powell", "gdp"],
    "AI & Semis": ["gpu", "nvda", "nvidia", "tsmc", "hbm", "llm", "inference", "ai", "semiconductor", "compute"],
    "Crypto & DeFi": ["btc", "eth", "sol", "defi", "staking", "on-chain", "etf", "stablecoin", "rollup"],
    "Biotech": ["fda", "phase 3", "trial", "glp-1", "biotech", "pdufa", "oncology", "mrna"],
    "Energy & Commodities": ["oil", "wti", "brent", "uranium", "copper", "lng", "solar", "grid", "opec"],
}


class TopicClassifierHydrator:
    """Classifies each post into a canonical market topic (SimClusters topic alignment)."""

    def hydrate(self, candidates: List[PostCandidate]) -> List[PostCandidate]:
        for c in candidates:
            if c.explicit_topic and c.explicit_topic in TOPIC_KEYWORDS:
                c.detected_topic = c.explicit_topic
            else:
                text_l = c.text.lower()
                best_topic = "Macro & Fed"
                best_hits = 0
                for topic, kws in TOPIC_KEYWORDS.items():
                    hits = sum(1 for kw in kws if kw in text_l)
                    if hits > best_hits:
                        best_hits = hits
                        best_topic = topic
                c.detected_topic = best_topic
            c.trace.append(f"Hydrator: TopicClassifier -> {c.detected_topic}")
        return candidates


class MarketROIOracleHydrator:
    """Hydrates author profile and their verified ROI strictly for the post's detected topic."""

    def __init__(self, authors_by_id: Dict[str, AuthorProfile]):
        self.authors_by_id = authors_by_id

    def hydrate(self, candidates: List[PostCandidate]) -> List[PostCandidate]:
        for c in candidates:
            author = self.authors_by_id.get(c.author_id)
            c.author = author
            if author and c.detected_topic:
                c.topic_roi = author.topic_rois.get(c.detected_topic)
                if c.topic_roi:
                    c.trace.append(
                        f"Hydrator: MarketROIOracle -> topic={c.detected_topic}, "
                        f"pred_roi={c.topic_roi.prediction_roi:+.1%} ({c.topic_roi.prediction_trades} mkts), "
                        f"stock_alpha={c.topic_roi.stock_alpha:+.1%} ({c.topic_roi.stock_trades} trades)"
                    )
                else:
                    c.trace.append(f"Hydrator: MarketROIOracle -> no verified ROI in {c.detected_topic}")
        return candidates
