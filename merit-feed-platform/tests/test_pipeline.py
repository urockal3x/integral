from merit_feed import (
    ActionProbabilities,
    AgeAndDedupFilter,
    AlgorithmWeights,
    AuthorProfile,
    ForYouCandidatePipeline,
    MarketROIOracleHydrator,
    PhoenixEngagementScorer,
    PhoenixSimClustersSource,
    PostCandidate,
    PostScoringAdjuster,
    ThunderInNetworkSource,
    TopicClassifierHydrator,
    TopicMarketROIScorer,
    TopicROIRecord,
)


def _make_pipeline(posts, authors):
    return ForYouCandidatePipeline(
        sources=[ThunderInNetworkSource(posts), PhoenixSimClustersSource(posts)],
        hydrators=[TopicClassifierHydrator(), MarketROIOracleHydrator(authors)],
        filters=[AgeAndDedupFilter()],
        scorers=[PhoenixEngagementScorer(), TopicMarketROIScorer(), PostScoringAdjuster()],
    )


def test_topic_specific_roi_beats_negative_roi_hype():
    authors = {
        "specialist": AuthorProfile(
            "specialist", "@Spec", "Specialist", 5000,
            topic_rois={"AI & Semis": TopicROIRecord("AI & Semis", 0.80, 30, 0.65, 25)},
        ),
        "hype": AuthorProfile(
            "hype", "@Hype", "Hype", 100000,
            topic_rois={"AI & Semis": TopicROIRecord("AI & Semis", -0.45, 25, -0.35, 20)},
        ),
    }
    posts = [
        PostCandidate("p_spec", "specialist", "HBM3e packaging supply chain", 2.0, "", "AI & Semis",
                      actions=ActionProbabilities(0.06, 0.03, 0.01, 0.02, 0.02, 0.03, 0.10, 0.002, 0.0001)),
        PostCandidate("p_hype", "hype", "AI to the moon!!", 1.0, "", "AI & Semis",
                      actions=ActionProbabilities(0.12, 0.04, 0.01, 0.03, 0.02, 0.02, 0.05, 0.004, 0.0002)),
    ]
    ranked = _make_pipeline(posts, authors).run("viewer", set(), AlgorithmWeights())
    assert ranked[0].post_id == "p_spec"
    assert ranked[0].roi_multiplier > 1.8
    assert ranked[1].roi_multiplier < 0.5


def test_cross_topic_isolation_prevents_spillover():
    authors = {
        "ai_star": AuthorProfile(
            "ai_star", "@AIStar", "AI Star", 10000,
            topic_rois={"AI & Semis": TopicROIRecord("AI & Semis", 1.20, 40, 0.95, 40)},
        ),
    }
    posts = [
        PostCandidate("p_ai", "ai_star", "GPU inference clusters", 2.0, "", "AI & Semis",
                      actions=ActionProbabilities(0.06, 0.03, 0.01, 0.02, 0.02, 0.03, 0.10, 0.002, 0.0001)),
        PostCandidate("p_bio", "ai_star", "FDA Phase 3 biotech trial", 2.0, "", "Biotech",
                      actions=ActionProbabilities(0.06, 0.03, 0.01, 0.02, 0.02, 0.03, 0.10, 0.002, 0.0001)),
    ]
    ranked = _make_pipeline(posts, authors).run("viewer", {"ai_star"}, AlgorithmWeights(topic_match_strictness=1.0))
    by_id = {p.post_id: p for p in ranked}
    assert by_id["p_ai"].roi_multiplier > 2.0
    assert by_id["p_bio"].roi_multiplier == 1.0


def test_48h_age_filter_drops_stale_posts():
    authors = {"a1": AuthorProfile("a1", "@A1", "A1", 1000)}
    posts = [
        PostCandidate("fresh", "a1", "Fed FOMC rates", 12.0, "", "Macro & Fed"),
        PostCandidate("stale", "a1", "Old Fed FOMC rates", 49.5, "", "Macro & Fed"),
    ]
    ranked = _make_pipeline(posts, authors).run("viewer", {"a1"}, AlgorithmWeights())
    assert [p.post_id for p in ranked] == ["fresh"]
