# MeritFeed: Integral's Feed-Ranking Engine

MeritFeed ranks Integral's **For You** feed so that reach goes to people who are verifiably good at what they're posting about, not to whoever gets the most engagement.

A post's score is its predicted engagement multiplied by the author's **verified skill in the topic of that post**. An author with a great `AI & Semis` record gets **no** boost when posting about `Biotech` unless they also have a verified `Biotech` record.

For the product context, see [../docs/concept.md](../docs/concept.md).

## How a post is ranked

1. **Sources:** posts from accounts you follow, plus posts from accounts you don't follow.
2. **Hydrators:** tag each post with a topic, then attach the author's verified record for that topic.
3. **Filter:** drop duplicates and posts older than 48 hours.
4. **Engagement score:** weighted predicted actions (replies, reposts, dwell time; "not interested" and reports count heavily against a post).
5. **Topic skill multiplier (0.15x–4x):** blends the author's topic prediction-market ROI, stock alpha and **calibration** (Brier score; 0 = perfect, 0.25 = coin flip). It's shrunk toward neutral by sample size: `confidence = n / (n + k)`.
6. **Adjustments:** each extra post from the same author counts for less (0.65 per post), posts from accounts you don't follow are discounted unless the author's multiplier is at least 1.6x, and estimated reach is projected.

The structure and naming are modeled on X's open-source ranking algorithm ([xai-org/x-algorithm](https://github.com/xai-org/x-algorithm), [twitter/the-algorithm](https://github.com/twitter/the-algorithm)). It doesn't use their code.

## Posts and picks

- **Posts** have no restrictions. Live commentary like "TOUCHDOWN" is fine.
- A post can optionally carry a **pick**, a graded prediction that counts toward a track record. A pick needs a market, a side, the price or odds at the moment of posting, and a written thesis (at least 20 characters). The server timestamps it, and it can't be changed afterwards. **Live picks** (posted after the event starts) are allowed and are graded at the live price.

## Modules

| File | Role |
|---|---|
| `merit_feed/models.py` | Data models: authors, topic records, posts, `Pick`, tunable `AlgorithmWeights` |
| `merit_feed/sources.py` | `ThunderInNetworkSource` (followed accounts), `PhoenixSimClustersSource` (not followed) |
| `merit_feed/hydrators.py` | `TopicClassifierHydrator`, `MarketROIOracleHydrator` |
| `merit_feed/filters.py` | `AgeAndDedupFilter` (48h cutoff, duplicates) |
| `merit_feed/scorers.py` | `PhoenixEngagementScorer`, `TopicMarketROIScorer` (topic skill + shrinkage), `PostScoringAdjuster` (diversity, out-of-network, reach) |
| `merit_feed/pipeline.py` | `ForYouCandidatePipeline`, which runs the stages in order |
| `merit_feed/server.py` | FastAPI server with sample data |
| `frontend/index.html` | Self-contained interactive demo (its own JavaScript copy of the ranking) |
| `tests/test_pipeline.py` | Pipeline, calibration, sample-size and pick tests |

## API

| Endpoint | What it does |
|---|---|
| `GET /api/for-you?top_k=20` | Ranked feed as JSON, including `sample_size`, `confidence`, `roi_multiplier`, `pick` and a score `trace` for each post |
| `POST /api/posts` | Add a post: `{"author_id", "text", "explicit_topic"?, "pick"?: {"market", "side", "price_at_post", "thesis", "live"?}}`. A pick with a missing or too-short thesis is rejected with 422. |

## Quickstart

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pytest -v
uvicorn merit_feed.server:app --reload --port 8000   # then open http://localhost:8000/docs
```

To see the demo page, open `frontend/index.html` in a browser.
