# Ranking engine

Ranks Integral's **For You** feed so reach goes to people who are verifiably good at what they post about, not to whoever gets the most engagement. Started as John's MeritFeed prototype; product context is in [docs/concept.md](../../../docs/concept.md) and the math is in [docs/scoring.md](../../../docs/scoring.md).

It's a **pure function**, `rankFeed(posts, context, weights?)`, with no database or network access. The caller passes candidate posts, the viewer's follows and the authors' skill records, and gets back a ranked list with a score breakdown for each post.

## How a post is ranked

1. **Filter:** drop duplicates, posts older than 48 hours, delayed picks not yet visible to this viewer (authors always see their own), and posts outside the selected market tab or topic.
2. **Engagement score:** weighted predicted actions (replies, reposts, dwell time…; "not interested" and reports count heavily against a post). Posts without an estimate get a neutral 1.0.
3. **Topic skill multiplier (0.15×–4×):** the author's record **in this post's topic only**:
   - `edge = mean / METRIC_SCALE[metric]`, capped to [−1, 2.5] (e.g. +3% CLV = 1.0 = "elite")
   - Calibration (Brier) is blended in when the author has picks with stated probabilities
   - Shrunk by sample size: `confidence = n / (n + k)`, `skill = confidence × edge`
   - `multiplier = 1 + skill × skillBoostStrength`
4. **Adjustments:** each extra post from the same author × 0.65; authors the viewer doesn't follow × 0.75 unless their multiplier is at least 1.6×.

All tunable numbers are in [`weights.ts`](weights.ts).

## Files

| File | What's in it |
|---|---|
| `types.ts` | Posts, picks, skill records, ranking context and output |
| `topics.ts` | Markets (feed tabs) and topics |
| `weights.ts` | Default weights and per-metric "elite" scale |
| `skill.ts` | Topic skill: shrinkage, normalized edge, calibration |
| `pipeline.ts` | `rankFeed` and its stages |
| `ranking.test.ts` | Behavior tests (run with `npm test`) |

Skill records are produced by the grading code in [`../scoring/`](../scoring/) (CLV, Brier, confidence ranges, fantasy metrics).
