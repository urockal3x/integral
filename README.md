# Integral

**A social network that pushes sharps, not engagement bait.**

X's feed rewards whatever gets the most engagement, so it rewards engagement bait. Integral's feed rewards people who are verifiably right about what they post about. That means people with real, linked track records in prediction markets, stocks, sports betting and fantasy sports.

> **Status:** early prototype. The feed-ranking engine (MeritFeed) and an interactive demo page work with sample data. There are no real accounts or data connections yet. The real app (Next.js + Supabase) is next; see [docs/architecture.md](docs/architecture.md).

## Start here

| If you want to… | Go to |
|---|---|
| Understand the product, decisions and roadmap | [docs/concept.md](docs/concept.md) |
| See what we're building first | [docs/mvp-spec.md](docs/mvp-spec.md) |
| See the tech stack and data model | [docs/architecture.md](docs/architecture.md) |
| Understand how skill is measured (CLV, fantasy, stocks) | [docs/scoring.md](docs/scoring.md) |
| Set up Git, VS Code and Gemini from scratch | [GETTING_STARTED.md](GETTING_STARTED.md) |
| Dig into the ranking engine | [merit-feed-platform/README.md](merit-feed-platform/README.md) |

## See the demo

Open `merit-feed-platform/frontend/index.html` in your browser (double-click it). No install is needed, but you do need an internet connection.

On the demo page you can:

- Publish posts, with or without a **pick** (a graded prediction that needs a written thesis and is locked when posted).
- Watch the feed re-rank by each author's verified skill **in the topic of the post**.
- Drag the sliders to change how much profit, calibration and sample size count.
- Click **Inspect Pipeline** on any post to see how its score was calculated.

## Run the backend and tests

Needs Python 3.9+.

```bash
cd merit-feed-platform
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

pytest -v                                            # run the tests
uvicorn merit_feed.server:app --reload --port 8000   # API at http://localhost:8000/docs
```

## Repo layout

```
docs/concept.md               Product concept, decisions, open questions, next steps
docs/mvp-spec.md              What we build first, by milestone
docs/architecture.md          Tech stack, data model, integrations
docs/scoring.md               How skill is measured
GETTING_STARTED.md            Beginner setup guide (Git, VS Code, Gemini)
merit-feed-platform/
  frontend/index.html         Interactive demo page (self-contained)
  merit_feed/                 Python ranking pipeline + FastAPI server
  tests/                      Pipeline tests
```

`merit-feed-platform/` is a **frozen prototype**. Its ranking logic is being ported to a single TypeScript module in the real app, so don't add features to it.
