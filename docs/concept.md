# Integral — Concept & Planning Document

*Last updated: 2026-11-29. Shared working document for Alex and John (jmmclaurincs-wq on GitHub).*

How to use this doc: it's the one plan both of us build toward. Product ideas live here; the ranking engine (MeritFeed, §5) lives in [`src/lib/ranking/`](../src/lib/ranking/). When we decide something, update §2. When something is still open, add it to §7.

*Origin: the idea, including the sportsbook, fantasy and tailing features, is John's. Alex wrote it down and fleshed it out, and both of us build on it from here.*

---

## 1. The Idea

**The core idea in one line:** a social network that pushes **sharps**, not engagement. X's feed rewards whatever gets the most engagement, which rewards engagement bait. Integral's feed rewards people who are verifiably right about what they're posting about.

**Integral** is an app, website and social network built around **verified performance**. It tracks and shows users' results across **stocks, sports betting, prediction markets, and fantasy sports**, and promotes the people who are genuinely good at it ("sharps"). Other users can follow ("tail") them.

**Positioning:** a *sharp-focused* social platform where reputation is earned through a verified, cross-market track record, not through follower counts or loud takes.

**Why "Integral":** it suggests integrity (verified, no bots, skin in the game) and an integrated record across every market.

---

## 2. Decisions So Far

| Topic | Decision |
|---|---|
| Audience | **US users only.** Feeds aren't strictly region-based. |
| Content integrity | Ban **bots, AI-generated content, and unoriginal content.** |
| Core data | Stock market, sports betting, and prediction markets (Polymarket-style). |
| Sharps | Proven sharps get **more exposure**. The MeritFeed ranking engine (§5) handles this. |
| Feed ranking | Reach depends on the author's verified skill **in the topic of the post**. A great AI-stocks record doesn't boost a Biotech post. |
| Skill, not profit | Ranking blends ROI, stock alpha and **calibration** (Brier score), weighted by sample size. |
| Posts vs. picks | **Posts** are unrestricted, including live commentary ("TOUCHDOWN"). **Picks** are graded predictions that count toward a track record. A pick needs a written thesis and is timestamped and locked at the price when it's posted. |
| Live picks | **Allowed.** They're graded at the live price at the moment of posting. |
| Fade feature | **Dropped** (2026-11-29). Bad performers get less reach in the feed; there's no separate fade board. |
| Feed layout | **"All" is the default feed**, mixing every market. Tabs for **Sports, Prediction Markets, Stocks and Fantasy** narrow it to one market, and topic filters (NFL, NBA, Macro…) narrow further. |
| Launch scope | **All four markets from day one through picks.** Anyone can post graded picks in any market immediately. Linked-account imports roll out one provider at a time (order in [mvp-spec.md](mvp-spec.md)). |
| Sports in ranking | **Yes.** Sports topics are added to the ranking engine, scored by closing line value (see [scoring.md](scoring.md)). |
| Tech stack | **Next.js + TypeScript, Supabase (Postgres database, logins, real-time chat), hosted on Vercel.** Reasons in [architecture.md](architecture.md). |
| Ranking logic | **One copy, in TypeScript, inside the app.** The Python and HTML prototypes are frozen until the port is done, then retired. |
| Fantasy platform | Mostly **ESPN** now, switching to **Sleeper** next season. Build the Sleeper integration; ESPN import is optional. |
| Paid picks | **Allowed later, only for proven sharps.** Eligibility needs a large, statistically meaningful record, not a hot streak (draft rules in [scoring.md](scoring.md#5-paid-picks-eligibility-draft)). **On hold** until the free product works and we've had legal review. |
| Pick visibility | **Delayed by default** so sharps keep their edge. Picks are graded at the price when posted, so the delay doesn't hurt the sharp's record. Paying for instant access is a possible later feature (on hold with paid picks). |
| Communities | **Yes, as a later phase:** Discord-style groups with chat and discussion, built around verified records (§4.6). |
| Tailing | Users can tail sharps. |
| Fantasy | Integrate **fantasy football and fantasy basketball** stats. |
| Pikkit | Don't depend on it. Build on or integrate the underlying data sources. |
| Repo | This repo ([urockal3x/integral](https://github.com/urockal3x/integral)). |

---

## 3. Competitive Landscape

The individual pieces already exist. The opening is the combination.

| Product | What it covers |
|---|---|
| **Pikkit** | Social sports bet tracking, verified bets, live leaderboards; syncs 30+ platforms. |
| **Action Network** | Bet tracking and betting content. |
| **Stocktwits / eToro** | Social investing and copy trading. |
| **Polymarket** | Leaderboards of on-chain prediction-market traders. |
| **Twitter/X cappers, Discords** | Informal pick-sharing, mostly unverified. |

**The gap Integral can own:** one verified identity and track record across stocks, sports, prediction markets and fantasy, on a platform where every account is a verified human, and where the feed rewards people for being right in the topic they're talking about.

---

## 4. Feature List

### 4.1 Trust & identity
- Verified humans only; bans on bots and AI accounts
- Ban AI-generated and unoriginal content (e.g. copied picks and reposted takes)
- US users only
- **Written thesis required on every pick** (this also helps enforce the anti-AI and anti-spam rules). Ordinary posts don't need one.
- **Picks are timestamped and locked** when posted, at the price or odds at that moment. They can't be edited or backdated. Live picks are fine.
- Ordinary posts, including live reactions during games, have **no timing restrictions**

### 4.2 Connected accounts & verified track record
- **Prediction markets:** Polymarket (a wallet signature gives a full on-chain history) and Kalshi (API)
- **Brokerages:** read-only positions and trades through an aggregator (SnapTrade or Plaid)
- **Sportsbooks:** bet sync through a third-party provider (e.g. SharpSports BetLink); fallback is screenshot/OCR or manual entry
- **Fantasy leagues:** football and basketball (platform to be decided; see §7)
- **Mandatory linking of all accounts** so users can't hide losing accounts
- **Unified track record** across every market on one profile
- **Paper track records:** newcomers build a verified, timestamped record with no real money

### 4.3 Ranking & discovery
- **Topic-tied reach:** a post's reach depends on the author's verified skill in that post's topic (built in MeritFeed, §5)
- **Feed tabs:** All (default), Sports, Prediction Markets, Stocks, Fantasy, plus topic filters within each
- Rank on **skill, not raw profit** (full method in [scoring.md](scoring.md)):
  - Sports: closing line value (CLV)
  - Prediction markets: CLV against the final pre-resolution price, plus calibration when a pick states a probability
  - Stocks: return vs. a benchmark over the same period
  - Fantasy: lineup efficiency and start/sit accuracy vs. consensus
- Show **sample sizes and confidence** *(built)*
- **More exposure for proven sharps** *(built)*, possibly with delayed publishing so their edge isn't destroyed
- Honest **tail-performance stats** (what followers would have made, including slippage)

**The profile and the feed answer different questions.** A profile shows a person's *whole* record across every market. The feed boost only uses their record in the topic of the post being ranked.

### 4.4 Tailing & monetization
- **Tail via deep link** that opens the sportsbook with the bet slip prefilled (no auto-betting)
- **Sportsbook affiliate revenue** (typically the largest revenue line)
- Possible paid picks from sharps (**needs legal review first**)

### 4.5 Fantasy & sports stats
- Link fantasy football and fantasy basketball leagues
- Custom scoring engine, since leagues use custom scoring (e.g. PPR, 6-point passing TDs)
- Fantasy track record: draft grades, waiver and trade results, start/sit accuracy, projections vs. actuals
- Player stats feed in-app

### 4.6 Communities (Discord-style groups) — later phase
Paid trading, betting and crypto groups mostly live on Discord today, and their leaders' records are almost never verified. Integral can offer the same kind of community with **every member's record visible and verified**.
- **Communities** with **channels**: live chat, discussion threads, and a picks channel
- **Picks and trades posted by members appear in the community automatically**, with verified-record badges
- Roles (owner, moderator, member), invites, moderation and reporting
- Paid communities later (on hold with paid picks)
- **Growth idea:** an Integral bot for Discord that posts a member's verified record and picks into *existing* Discord servers. Groups already living on Discord can prove their record, and their members discover Integral.

---

## 5. Ranking Engine: MeritFeed

*First prototype by John; we both extend it. Code: [`src/lib/ranking/`](../src/lib/ranking/). John's original demo: [`prototype/meritfeed-demo.html`](../prototype/meritfeed-demo.html).*

MeritFeed is the "For You" feed ranking for Integral, and the part of the idea that's built so far. It turns "push sharps, not engagement bait" into a working algorithm: engagement still counts, but it's multiplied by the author's verified skill in the topic of the post. The app's home page shows it working on sample data. It's early, so expect to reshape or replace parts of it as the rest of Integral gets built.

### What it does
1. **Gathers posts** from accounts you follow, plus accounts you don't follow.
2. **Filters** out duplicates, anything older than 48 hours, delayed picks that aren't visible yet, and posts outside the selected market tab.
3. **Uses the post's topic**, chosen by the author: NFL, NBA, MLB, NHL, college sports, soccer, Politics, Macro & Fed, Crypto, AI & Semis, Biotech, Energy, Fantasy Football and Fantasy Basketball.
4. **Scores predicted engagement** (replies, reposts, dwell time; reports count heavily against a post). It's modeled on the structure of X's open-source ranking algorithm.
5. **Multiplies that score by the author's verified skill in that exact topic.** The multiplier ranges from 0.15x to 4x and is shrunk toward neutral when the author has only a few graded picks.
6. **Adjusts the final order:** each extra post from the same author counts for less, and high-skill accounts you don't follow can break through to your feed.

### Pieces
| Part | Where |
|---|---|
| Ranking engine (TypeScript) + tests | `src/lib/ranking/` |
| Skill math (CLV, calibration, fantasy) + tests | `src/lib/scoring/` |
| Feed page with sample data | `src/app/page.tsx` |
| John's original interactive demo (frozen) | `prototype/meritfeed-demo.html` |

### How it lines up with the ideas above
| Integral idea | MeritFeed today |
|---|---|
| "Skin in the game": take only counts where you have a record (§9.1) | ✅ Topic-tied multiplier, with no spillover between topics |
| Sample sizes and confidence (§4.3) | ✅ Shrinkage `n / (n + k)`, shown on each post |
| More exposure for sharps (§4.3) | ✅ Up to 4x, plus out-of-network breakthrough |
| Skill, not profit (§4.3) | ✅ CLV, excess return, start/sit edge and calibration; risk adjustment for stocks later |
| Picks with thesis and lock (§4.1) | 🟡 Delayed-pick visibility is in the engine; posting and locking need the database |
| Polymarket, Kalshi, brokerages (§4.2) | 🟡 Modeled, but with sample data, not real connections |
| Sports betting and fantasy (§4.2, §4.5) | 🟡 Topics and skill math are in; data connections aren't yet |
| Verified humans, anti-AI rules (§4.1) | ❌ Not yet (needs accounts and sign-up first) |

### Prototype changes, 2026-11-29 (before the port)
- **Calibration in ranking:** the Brier score (already in the data) now feeds the skill blend, so accurate forecasters outrank lucky ones with the same ROI. A new "Calibration Weight" slider on the demo page controls it.
- **Picks:** posts can optionally carry a pick (market, side, price at posting, thesis, live flag). Picks need a thesis of at least 20 characters, and the server sets the timestamp. Picks can't be changed after posting. Ordinary posts are unaffected.
- **Sample sizes** are shown on every feed card and in the score trace, and returned by the API.
- The leaderboard now sorts by blended skill instead of raw ROI.
- Removed the duplicate single-file version (`merit_feed_app.py`) and the zip.

### Ported to TypeScript (2026-11-29)
The ranking now lives in one place, `src/lib/ranking/`. The Python prototype was retired, and its tests were ported along with new ones. Skill now comes from the [scoring.md](scoring.md) metrics (CLV, excess return, start/sit edge), sports and fantasy topics were added, delayed picks stay hidden until visible, and feeds can be filtered by market tab.

---

## 6. Feasibility by Data Source

| Source | Difficulty | Notes |
|---|---|---|
| **Polymarket** | Easiest | On-chain data; the user proves wallet ownership with a signed message. |
| **Kalshi** | Easy | Has an API. |
| **Brokerages** | Moderate | SnapTrade or Plaid provide read-only data, at a cost per connected account. Auto-copying trades pulls in securities regulation, so avoid it. |
| **Sportsbooks** | Hard | No public consumer-account APIs at DraftKings, FanDuel, etc. Use a bet-sync vendor. Brittle and varies by state. |
| **Fantasy** | Easy to moderate | Sleeper has a free public read API; ESPN is unofficial; Yahoo needs OAuth. |

### Pikkit and its alternatives
- No public Pikkit API or developer program found, and it's a direct competitor.
- Pikkit itself uses OpticOdds for odds and bet-tracking data.
- **SharpSports (BetLink)** is a Plaid-style API that returns account balance and bet history through a hosted linking UI. It's the most direct route to sportsbook sync. SportsDataIO also resells it as a widget.
- Pricing for SharpSports and OpticOdds needs a sales conversation. Check it before committing.
- Manual or screenshot entry covers sportsbooks in the MVP.

---

## 7. Open Decisions

The original seven were decided on 2026-11-29 (see §2). Still open:

1. **Default pick delay:** how long, and whether sharps choose it (proposal in [mvp-spec.md](mvp-spec.md#pick-visibility)).
2. **Sports odds data provider:** we need a paid odds feed to lock and grade sports picks honestly. Compare cost and coverage (options in [architecture.md](architecture.md#integrations)).
3. **Paid-picks thresholds:** confirm the draft numbers in [scoring.md](scoring.md#5-paid-picks-eligibility-draft) when we take paid features off hold.
4. **Polymarket for US users:** check which Polymarket platform US users actually trade on, and whether its data is public (see [architecture.md](architecture.md#integrations)).

---

## 8. Risks & Problems to Solve

**Sharps may not want to be here.** Real sharps get limited by sportsbooks, and public tailing moves lines and erodes their edge. Mitigate with delayed posts, or by promoting "sharp-adjacent" users rather than only the very top.

**Skill vs. luck.** Profit rankings mostly surface lucky people. Use CLV, risk-adjusted returns and calibration, and show sample sizes. *(Calibration and sample sizes are now in MeritFeed.)*

**Gaming the system.** Users can hide losing accounts and link only winners. Require all accounts to be linked, and lock picks at the price when posted.

**Cold start.** A network of sharps is empty without sharps, and sharps won't come without followers. Paper track records and fantasy help bring in non-gamblers first.

**Legal & platform.**
- Investment-adviser rules if users recommend trades or sell picks
- State gambling-advertising rules
- Apple and Google gambling-related app policies
- Securities rules if the app ever executes trades for others
- Read all of these before launch, and talk to a lawyer

---

## 9. Ways to Make Integral Stand Out

1. **"Skin in the game" as the brand:** your reach on a topic comes from your verified record in that topic. MeritFeed already does this.
2. **Rank on process, not P&L:** luck-adjusted rankings set us apart from every capper site.
3. **Paper track records:** solves cold start and softens responsible-gambling concerns.
4. **Honest tail performance:** show when sharps' picks don't hold up for followers.
5. **Required thesis on picks:** quality control and a natural filter against AI spam.
6. **Launch narrow:** prediction markets first, then expand.

---

## 10. Next Steps

Done 2026-11-29: decisions 1–7 made; MVP spec ([mvp-spec.md](mvp-spec.md)), stack and data model ([architecture.md](architecture.md)), and scoring methods ([scoring.md](scoring.md)) drafted.

1. **Create free Supabase and Vercel accounts** (Alex or John), so the app has a database and a place to run.
2. **Scaffold the app and port the ranking engine to TypeScript**, with tests matching the Python prototype's. Then retire the prototypes.
3. **Build Milestone 1** from the MVP spec: sign-up, profiles, posts and picks, the ranked feed with tabs.
4. **Connect Polymarket and Kalshi**, then test with our own accounts.
5. **Choose a sports odds provider** (open decision 2) and add sports pick locking and grading.
6. **Add Sleeper fantasy** before next season.
7. **Later:** communities, brokerages, sportsbook sync, then paid features after a lawyer consult.

---

*Sources for the vendor research: Pikkit's App Store listing, OpticOdds' Pikkit case study, SharpSports' product pages, and SportsDataIO's bet tracker guide. Check current pricing and terms directly.*
