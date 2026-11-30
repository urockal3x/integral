from typing import List
from .models import PostCandidate


class ThunderInNetworkSource:
    """Mirrors xai-org/x-algorithm thunder/ in-memory store for followed accounts."""

    def __init__(self, post_store: List[PostCandidate]):
        self.post_store = post_store

    def fetch(self, viewer_id: str, following_ids: set[str]) -> List[PostCandidate]:
        results = []
        for p in self.post_store:
            if p.author_id in following_ids:
                p.in_network = True
                p.source = "thunder_in_network"
                p.trace.append("Source: ThunderInNetworkSource (followed)")
                results.append(p)
        return results


class PhoenixSimClustersSource:
    """Mirrors phoenix/ two-tower + simclusters/ out-of-network topic discovery."""

    def __init__(self, post_store: List[PostCandidate]):
        self.post_store = post_store

    def fetch(self, viewer_id: str, following_ids: set[str]) -> List[PostCandidate]:
        results = []
        for p in self.post_store:
            if p.author_id not in following_ids:
                p.in_network = False
                p.source = "phoenix_simclusters_oon"
                p.trace.append("Source: PhoenixSimClustersSource (out-of-network)")
                results.append(p)
        return results
