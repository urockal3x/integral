from collections import defaultdict
from typing import List
from .models import PostCandidate, AlgorithmWeights, TopicROIRecord


COIN_FLIP_BRIER = 0.25


def _clamp(val: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, val))


def calibration_skill(brier_score: float) -> float:
    """Maps a Brier score to skill: 1.0 = perfect, 0.0 = coin flip, negative = worse than a coin flip."""
    return _clamp((COIN_FLIP_BRIER - brier_score) / COIN_FLIP_BRIER, -1.0, 1.0)


def topic_skill(record: TopicROIRecord, weights: AlgorithmWeights) -> float:
    """
    Blends an author's record in one topic into a single skill number:
    prediction-market ROI, stock alpha, and (when available) prediction-market calibration.
    """
    parts = [
        (_clamp(record.prediction_roi, -0.80, 2.50), weights.prediction_roi_weight),
        (_clamp(record.stock_alpha, -0.80, 2.50), weights.stock_alpha_weight),
    ]
    if record.brier_score is not None and record.prediction_trades > 0 and weights.calibration_weight > 0:
        parts.append((calibration_skill(record.brier_score), weights.calibration_weight))
    w_sum = max(1e-6, sum(w for _, w in parts))
    return sum(v * w for v, w in parts) / w_sum


class PhoenixEngagementScorer:
    """Mirrors Phoenix multi-action probability scoring using home-mixer/params/param.rs weights."""

    def score(self, candidates: List[PostCandidate], weights: AlgorithmWeights) -> List[PostCandidate]:
        for c in candidates:
            a = c.actions
            if not a:
                c.base_score = 1.0
            else:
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
                c.base_score = max(0.1, raw)
            c.final_score = c.base_score
            c.trace.append(f"Scorer: PhoenixEngagement -> base_score={c.base_score:.2f}")
        return candidates


class TopicMarketROIScorer:
    """
    Ties For You reach to the author's verified skill strictly within the topic of the post:
    prediction-market ROI, stock alpha, and prediction-market calibration (Brier score),
    with Bayesian sample-size shrinkage.
    """

    def score(self, candidates: List[PostCandidate], weights: AlgorithmWeights) -> List[PostCandidate]:
        for c in candidates:
            topic_roi = c.topic_roi
            author = c.author

            if topic_roi is not None:
                n_total = topic_roi.prediction_trades + topic_roi.stock_trades
                conf = n_total / (n_total + max(1, weights.shrinkage_k))
                topic_blended_roi = topic_skill(topic_roi, weights)
            else:
                n_total = 0
                conf = 0.0
                topic_blended_roi = 0.0
            c.sample_size = n_total
            c.confidence = conf

            # Optional cross-topic spillover if strictness < 1.0
            global_roi = 0.0
            if author and author.topic_rois and weights.topic_match_strictness < 1.0:
                vals = [topic_skill(r, weights) for r in author.topic_rois.values()]
                global_roi = sum(vals) / len(vals)

            effective_roi = (
                weights.topic_match_strictness * (conf * topic_blended_roi)
                + (1.0 - weights.topic_match_strictness) * global_roi
            )

            multiplier = _clamp(1.0 + effective_roi * weights.roi_boost_strength, 0.15, 4.0)
            c.roi_multiplier = multiplier
            c.final_score = c.base_score * multiplier
            c.trace.append(
                f"Scorer: TopicMarketROI -> n={n_total}, conf={conf:.2f}, eff_roi={effective_roi:+.1%}, "
                f"multiplier={multiplier:.2f}x"
            )
        return candidates


class PostScoringAdjuster:
    """Applies out-of-network discount (with high-ROI breakthrough), author diversity decay, and reach projection."""

    def score(self, candidates: List[PostCandidate], weights: AlgorithmWeights) -> List[PostCandidate]:
        # Sort preliminarily so author diversity decay penalizes repeat posts after the author's best post
        candidates.sort(key=lambda c: c.final_score, reverse=True)
        author_counts = defaultdict(int)

        for c in candidates:
            idx = author_counts[c.author_id]
            author_counts[c.author_id] += 1
            c.diversity_factor = weights.author_diversity_decay ** idx

            if c.in_network:
                c.oon_factor = 1.0
            else:
                # High-ROI specialists can break through the OON discount
                c.oon_factor = 1.0 if c.roi_multiplier >= weights.oon_breakthrough_multiplier else weights.oon_discount

            c.final_score = c.final_score * c.diversity_factor * c.oon_factor
            followers = c.author.followers if c.author else 1000
            c.estimated_reach = int(max(120, (c.final_score ** 1.35) * 420 + (followers * 0.18 * c.roi_multiplier)))
            c.trace.append(
                f"Adjuster: diversity={c.diversity_factor:.2f}, oon={c.oon_factor:.2f} -> "
                f"final={c.final_score:.2f}, est_reach={c.estimated_reach:,}"
            )
        return candidates
