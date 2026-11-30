# MeritFeed: Topic-Tied Market ROI Recommendation Platform

Built on the open-source architecture of [**xai-org/x-algorithm**](https://github.com/xai-org/x-algorithm) and [**twitter/the-algorithm**](https://github.com/twitter/the-algorithm).

MeritFeed modifies the standard `ForYouCandidatePipeline` so that posts generating the highest reach on the **For You** feed are tied to:
1. The **topic** the user is posting about (via `TopicClassifierHydrator` + `SimClusters`).
2. The author's **verified ROI in Prediction Markets and Stock Markets** *specifically within that topic* (via `MarketROIOracleHydrator` + `TopicMarketROIScorer`).

An author with +90% alpha in `AI & Semis` does **not** receive an algorithmic boost when posting about `Biotech` unless they also have verified ROI in `Biotech`.

## Architecture Mapping to `xai-org/x-algorithm`

| `xai-org/x-algorithm` Component | MeritFeed Module | Role |
|---|---|---|
| `candidate-pipeline` (Source, Hydrator, Filter, Scorer, Selector) | `merit_feed/pipeline.py` | Composable stage runner |
| `thunder/` + `phoenix/` + `simclusters/` | `merit_feed/sources.py` | In-network (`ThunderSource`) & out-of-network topic-clustered (`PhoenixSimClustersSource`) retrieval |
| `home-mixer` Hydrators | `merit_feed/hydrators.py` | `TopicClassifierHydrator` & `MarketROIOracleHydrator` (per-topic prediction & equity ROI) |
| `home-mixer/params/param.rs` + `phoenix/` | `merit_feed/scorers.py` | `PhoenixEngagementScorer` + `TopicMarketROIScorer` (with Bayesian sample-size shrinkage) + `AuthorDiversityScorer` |
| `visibility-filtering/` + Age Filter | `merit_feed/filters.py` | 48-hour age cutoff, duplicate removal, muted/safety filtering |
| `home-mixer/server.rs` (gRPC) | `merit_feed/server.py` | FastAPI REST server (`/api/for-you`, `/api/posts`, `/api/weights`) |

## Quickstart

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install fastapi uvicorn pydantic pytest
pytest -v
uvicorn merit_feed.server:app --reload --port 8000
```
