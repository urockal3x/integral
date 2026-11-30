from collections import defaultdict
from typing import List
from .models import PostCandidate, AlgorithmWeights


def _clamp(val: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, val))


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
    Ties For You reach to the author's verified Prediction & Stock Market ROI
    strictly within the topic of the post, with Bayesian sample-size shrinkage.
    """

    def score(self, candidates: List[PostCandidate], weights: AlgorithmWeights) -> List[PostCandidate]:
        for c in candidates:
            topic_roi = c.topic_roi
            author = c.author

            if topic_roi is not None:
                n_total = topic_roi.prediction_trades + topic_roi.stock_trades
                conf = n_total / (n_total + max(1, weights.shrinkage_k))
                pred_r = _clamp(topic_roi.prediction_roi, -0.80, 2.50)
                stock_r = _clamp(topic_roi.stock_alpha, -0.80, 2.50)
                w_sum = max(1e-6, weights.prediction_roi_weight + weights.stock_alpha_weight)
                topic_blended_roi = (
                    pred_r * weights.prediction_roi_weight + stock_r * weights.stock_alpha_weight
                ) / w_sum
            else:
                conf = 0.0
                topic_blended_roi = 0.0

            # Optional cross-topic spillover if strictness < 1.0
            global_roi = 0.0
            if author and author.topic_rois and weights.topic_match_strictness < 1.0:
                vals = [
                    (
                        _clamp(r.prediction_roi, -0.80, 2.50) * weights.prediction_roi_weight
                        + _clamp(r.stock_alpha, -0.80, 2.50) * weights.stock_alpha_weight
                    )
                    / max(1e-6, weights.prediction_roi_weight + weights.stock_alpha_weight)
                    for r in author.topic_rois.values()
                ]
                global_roi = sum(vals) / len(vals)

            effective_roi = (
                weights.topic_match_strictness * (conf * topic_blended_roi)
                + (1.0 - weights.topic_match_strictness) * global_roi
            )

            multiplier = _clamp(1.0 + effective_roi * weights.roi_boost_strength, 0.15, 4.0)
            c.roi_multiplier = multiplier
            c.final_score = c.base_score * multiplier
            c.trace.append(
                f"Scorer: TopicMarketROI -> conf={conf:.2f}, eff_roi={effective_roi:+.1%}, "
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
