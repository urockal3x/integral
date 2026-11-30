# How Integral Measures Skill

*Draft, 2026-11-29. Companion to [concept.md](concept.md). This is the math behind "push sharps, not engagement".*

## 1. The core principle: grade the decision, not just the result

A single bet or trade outcome is mostly luck. Over 10 bets, a pure coin-flipper goes **7–3 or better about 17% of the time**. With 1,000 users, about 170 of them would look "hot" by chance alone. Ranking by recent profit mostly promotes lucky people.

So wherever possible, Integral measures **whether you got a better price than the market's final, best-informed price**. Sharps consistently beat the closing price; lucky people don't. This shows up after dozens of picks instead of thousands. Profit (ROI) still counts, but with heavy shrinkage for small samples (§4).

**Every pick is graded at the price when it was posted, and that price is captured by our server from a data feed, not typed in by the user.** Otherwise people could enter better odds than they actually got.

---

## 2. Sports: closing line value (CLV)

**Idea:** the closing line, the odds right before the game starts, is the most accurate public estimate of the true probability. If you consistently bet at better prices than the close, you're finding value before the market does.

### Step 1 — convert odds to implied probability
American odds `o`:
- Favorite (`o < 0`): `p = -o / (-o + 100)`. Example: −110 → 110 / 210 = **52.38%**
- Underdog (`o > 0`): `p = 100 / (o + 100)`. Example: +110 → 100 / 210 = **47.62%**

### Step 2 — remove the bookmaker's margin from the closing line
The two sides of a closing line add up to more than 100%; the extra is the book's margin ("vig"). Divide each side by the total:

`p_close_fair = p_close_side / (p_close_side + p_close_other_side)`

### Step 3 — compare
`CLV = p_close_fair / p_bet − 1`

**Worked example:** you take Chiefs −3.5 at **−110** (52.38%). At kickoff it's Chiefs −3.5 **−130** / Bills +3.5 **+110**.
- Closing implied: 130/230 = 56.52% and 47.62%; total 104.14%
- Fair closing probability for Chiefs: 56.52 / 104.14 = **54.27%**
- CLV = 54.27 / 52.38 − 1 = **+3.6%** → you beat the close

### Details to handle
- **The line moves, not just the price** (−3.5 becomes −4.5). Compare at the same number if the feed has alternate lines; otherwise convert the point difference to probability with a standard per-sport table. MVP: grade moneylines and same-number spreads and totals; add point conversion later.
- **Live picks** have no clean "closing line". Grade them against the price a fixed time later (e.g. 5 minutes), or by result only. MVP: result only, clearly labeled "live".
- **Data:** we need opening and closing odds plus final scores from a sports odds provider (options in [architecture.md](architecture.md#integrations)).

---

## 3. Other markets

### Prediction markets (Polymarket, Kalshi)
- **CLV equivalent:** compare your entry price with the market's last price before it resolves, for example 1 hour before close. Buying "Yes" at 41¢ when it trades at 55¢ just before resolution = **+14 points**.
- **ROI** from resolved positions, with shrinkage (§4).
- **Calibration (Brier score)** only works when someone states a probability. A trade at 41¢ doesn't mean you think it's 41% likely; it means you think it's *more* than 41%. So picks get an optional **"My probability"** field, and Brier is computed only from those: `Brier = average of (your probability − outcome)²`, where outcome is 1 or 0. 0 is perfect; 0.25 is a coin flip.
  - *Note for the ranking port:* the prototype currently applies Brier to sample trade data. In the real app, Brier only comes from picks with a stated probability.

### Stocks
- **Excess return:** your return minus a benchmark's return (SPY, or a sector ETF such as SMH for semiconductors) **over the same holding period**. This removes "everything went up this month".
- **Calls without a position** (a post saying "long NVDA"): grade the excess return over a fixed window after posting, e.g. 5 and 20 trading days. That's the stock version of CLV.
- **Risk adjustment, later:** once someone has enough history, use the information ratio (average excess return ÷ its volatility) so big lucky swings don't dominate.

### Fantasy (Sleeper, ESPN)
Weekly lineups give clean, frequent decisions to grade:
- **Lineup efficiency** = points your starters scored ÷ points of the best possible lineup from your roster that week. Example: 112.4 / 131.0 = **85.8%**. It needs no projections, so it's the MVP metric.
- **Start/sit skill vs. consensus:** only count the decisions where you *disagreed* with consensus projections, such as starting a player ranked lower than one you benched. Did your choice outscore? This isolates skill from "everyone starts the obvious stars."
- **Later:** waiver and trade results (rest-of-season points gained vs. given up), and draft value (points from your picks vs. what their draft slot typically produces).
- **Data:** Sleeper's free public API provides rosters, starters and per-player weekly points. ESPN has only an unofficial API (private leagues need login cookies, and it breaks easily), so we build Sleeper first.

---

## 4. Turning results into a topic skill score

For each user × topic (e.g. "NFL", "Macro & Fed"):

1. **Average the per-pick metric:** CLV for sports and prediction markets, excess return for stocks, decision accuracy for fantasy.
2. **Shrink toward zero for small samples**, as MeritFeed already does: `confidence = n / (n + k)`, `skill = confidence × average`.
3. **Show the uncertainty:** `average ± 1.96 × (std dev / √n)` is a 95% range.
   Example: +2.1% average CLV over 214 picks, std dev 6% → ±0.8% → **"+2.1% CLV (95% range +1.3% to +2.9%) over 214 picks"**
4. **Feed the ranking engine:** the topic skill score replaces the ROI/alpha blend in the MeritFeed multiplier (`0.15x–4x`), so the "skill in this topic" structure stays the same.

Profiles show the full record across every market. The feed boost uses only the topic of the post being ranked.

---

## 5. Paid picks eligibility (draft)

*On hold until the free product works and we've had legal review.*

The goal is that a hot streak never qualifies; only a record that's very unlikely to be luck does. Draft rules, per topic:

| Rule | Draft threshold |
|---|---|
| Graded picks in the topic | ≥ 250 |
| Time span | ≥ 90 days |
| Skill | Lower end of the 95% range is **above zero** (e.g. CLV range +0.4% to +2.8% qualifies; −0.3% to +3.1% doesn't) |
| Identity | Verified human, US resident, in good standing |
| Ongoing | Eligibility is re-checked monthly and lost if the range drops below zero |

Why so strict: as §1 shows, short streaks happen by chance constantly. Requiring the whole confidence range to sit above zero is what separates a proven edge from a good week.
