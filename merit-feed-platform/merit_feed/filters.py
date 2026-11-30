from typing import List
from .models import PostCandidate, AlgorithmWeights


class AgeAndDedupFilter:
    """Mirrors xai-org/x-algorithm 48-hour age cutoff and duplicate candidate removal."""

    def apply(self, candidates: List[PostCandidate], weights: AlgorithmWeights) -> List[PostCandidate]:
        seen = set()
        for c in candidates:
            if c.post_id in seen:
                c.is_filtered = True
                c.filter_reason = "Duplicate post_id"
                continue
            seen.add(c.post_id)

            if c.age_hours > weights.max_age_hours:
                c.is_filtered = True
                c.filter_reason = f"Age {c.age_hours:.1f}h > {weights.max_age_hours:.1f}h cutoff"
                continue

            c.trace.append(f"Filter: Passed (age={c.age_hours:.1f}h <= {weights.max_age_hours:.1f}h)")
        return candidates
