from typing import Protocol, List
from .models import PostCandidate, AlgorithmWeights


class Source(Protocol):
    def fetch(self, viewer_id: str, following_ids: set[str]) -> List[PostCandidate]: ...


class Hydrator(Protocol):
    def hydrate(self, candidates: List[PostCandidate]) -> List[PostCandidate]: ...


class Filter(Protocol):
    def apply(self, candidates: List[PostCandidate], weights: AlgorithmWeights) -> List[PostCandidate]: ...


class Scorer(Protocol):
    def score(self, candidates: List[PostCandidate], weights: AlgorithmWeights) -> List[PostCandidate]: ...


class ForYouCandidatePipeline:
    """
    Composable pipeline modeled after xai-org/x-algorithm's candidate-pipeline crate
    and home-mixer's ForYouCandidatePipeline.
    Stages: Source -> Hydrator -> Pre-Filter -> Scorer -> Selector.
    """

    def __init__(
        self,
        sources: List[Source],
        hydrators: List[Hydrator],
        filters: List[Filter],
        scorers: List[Scorer],
    ):
        self.sources = sources
        self.hydrators = hydrators
        self.filters = filters
        self.scorers = scorers

    def run(
        self,
        viewer_id: str,
        following_ids: set[str],
        weights: AlgorithmWeights,
        top_k: int = 50,
    ) -> List[PostCandidate]:
        candidates: List[PostCandidate] = []
        for src in self.sources:
            candidates.extend(src.fetch(viewer_id, following_ids))

        for hydrator in self.hydrators:
            candidates = hydrator.hydrate(candidates)

        for flt in self.filters:
            candidates = flt.apply(candidates, weights)

        active = [c for c in candidates if not c.is_filtered]
        for scorer in self.scorers:
            active = scorer.score(active, weights)

        active.sort(key=lambda c: c.final_score, reverse=True)
        return active[:top_k]
