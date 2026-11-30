# Integral Architecture

*Draft, 2026-11-29. Companion to [concept.md](concept.md) and [mvp-spec.md](mvp-spec.md).*

## Stack

| Layer | Choice | What it does for us |
|---|---|---|
| Website and server code | **Next.js** (React) in **TypeScript** | One codebase for the pages people see and the server logic behind them |
| Database | **Postgres via Supabase** | Stores users, posts, picks, records |
| Logins | **Supabase Auth** | Email, Google sign-in, and phone (SMS) verification |
| Real-time chat (communities) | **Supabase Realtime** | Live messages without running our own chat servers |
| File storage | **Supabase Storage** | Profile pictures, bet-slip screenshots |
| Hosting | **Vercel** | Every push to `main` deploys the live site automatically |
| Scheduled jobs | **Vercel Cron** | Capture closing lines, grade picks, sync linked accounts |
| Tests | **Vitest** | Unit tests, including the ranking engine |
| Phones | **Mobile-friendly website first**; a native app later with Expo (React Native), reusing the TypeScript code | |

**Why this stack:**
- **It's the most common setup for this kind of app.** AI coding tools (Gemini, Claude) produce their best work with it, and tutorials are everywhere. That matters most for a team where one person doesn't code and the other doesn't do web.
- **It's one language end to end.** TypeScript covers the pages, server and ranking engine. Keeping Python for the backend would mean two languages, two deploys and two sets of tools.
- **Supabase covers the hard infrastructure** (database, logins, chat, storage) with a free tier, so we don't run servers.
- **Vercel deploys from GitHub** with no server setup, also with a free tier.

For Alex (from C++): TypeScript is JavaScript with static types, close to what you know. Next.js lets one project hold both the UI and the server functions, and Supabase is a hosted Postgres with an SDK.

## Ranking engine

**Decision:** the ranking lives in **one place**, a pure TypeScript module at `src/lib/ranking/`. It has no database or network code, only functions that take posts plus skill records and return a ranked list.

- Ported from the Python prototype stage by stage (sources → filter → engagement score → topic skill multiplier → adjustments), with the prototype's tests ported alongside, so behavior matches.
- **Changes while porting:**
  - Add sports and fantasy topics.
  - Use the topic skill score from [scoring.md](scoring.md#4-turning-results-into-a-topic-skill-score) (CLV, excess return, fantasy accuracy) instead of raw ROI and alpha.
  - Brier comes only from picks with a stated probability.
- It runs on the server when someone loads their feed. When there's real traffic, we can precompute scores in a scheduled job without changing the module.
- **Done 2026-11-29:** the port is in `src/lib/ranking/` (24 tests across ranking and scoring). The Python prototype is deleted, and John's demo page is kept at `prototype/meritfeed-demo.html` for reference. The app's home page (`src/app/page.tsx`) renders the ranked feed from sample data.
- **Tuning to revisit with real data:** the "elite" scale per metric (`METRIC_SCALE` in `weights.ts`), and whether the boost should use the lower end of the 95% range instead of the shrunk average, so records that might still be luck get less of a boost.

## Data model (first draft)

Postgres tables. "→" marks a reference to another table.

**People**
- `profiles`: id (= login user id), handle, display_name, bio, avatar_url, phone_verified_at, us_resident_confirmed_at, created_at
- `follows`: follower_id → profiles, followee_id → profiles, created_at

**What people trade on**
- `markets`: the four markets, i.e. `sports`, `prediction`, `stocks`, `fantasy`
- `topics`: id, market → markets, name (NFL, NBA, MLB, NHL, NCAAF, NCAAB, Soccer, Politics, Macro & Fed, Crypto, AI & Semis, Biotech, Energy…)
- `events`: id, topic_id → topics, name, starts_at, source, external_id. A game, a prediction market, an earnings date.

**Posts and picks**
- `posts`: id, author_id → profiles, topic_id → topics, body, created_at, community_channel_id (nullable, → channels)
- `picks` (0 or 1 per post):
  - **What was picked:** post_id → posts, event_id → events, selection (e.g. "Chiefs −3.5", "Yes", "Long NVDA"), thesis, stated_probability (nullable)
  - **Locking:** price_at_post (**captured by the server**), posted_at (**set by the server**), visible_at (posted_at + delay), is_live
  - **Grading:** closing_price, result (pending / win / loss / push / void), clv, graded_at
- `engagements`: post_id, user_id, kind (like, reply, repost, dwell…), created_at. Feeds the engagement half of ranking.

**Verified records**
- `linked_accounts`: id, user_id, provider (polymarket, kalshi, sleeper, espn, snaptrade, sharpsports), external_id (e.g. wallet address), verified_at, last_synced_at, status
- `imported_positions`: id, linked_account_id, topic_id, instrument, side, size, entry_price, entry_at, exit_price, exit_at, closing_price, pnl, result
- `fantasy_weeks`: user_id, linked_account_id, season, week, starter_points, optimal_points, contrarian_decisions, contrarian_correct
- `skill_records`: user_id, topic_id, n, metric (clv / excess_return / lineup_efficiency…), mean, std_dev, ci_low, ci_high, brier (nullable), updated_at. **This is what the ranking engine reads.**

**Communities** (later phase)
- `communities`: id, owner_id, name, description, visibility (public / private)
- `community_members`: community_id, user_id, role (owner / moderator / member), joined_at
- `channels`: id, community_id, name, kind (chat / threads / picks)
- `messages`: id, channel_id, author_id, body, pick_id (nullable), reply_to_id (nullable), created_at

**Trust and safety**
- `reports`: id, reporter_id, post_id or message_id, reason, status, created_at

Supabase row-level security rules control who can read and write each table. For example, only the author can delete their post, nobody can edit a pick after it's posted, and a pick's selection isn't readable by other users before `visible_at`.

## Integrations

| Provider | How we connect | Notes |
|---|---|---|
| **Polymarket** | The user enters their wallet address and **signs a message** with their wallet. That's free, needs no transaction, and proves they own it. Our server then reads the wallet's history from Polymarket's public data API. | Checked 2026-11-29: the old API is retired; the current one is `https://data-api.polymarket.com/v2/` (`/trades?user=`, `/activity?user=`, `/positions?user=`), public, no key, with paged results. Check endpoint names against [Polymarket's docs](https://docs.polymarket.com/api-reference/data-api/overview) when building. **Open question:** US users may trade on Polymarket's US platform rather than the on-chain international one. Find out which, and whether its history is publicly readable. |
| **Kalshi** | Kalshi's API | US-regulated, and now has sports contracts as well. **Check before building** whether Kalshi offers read-only access for third-party apps. Storing a user's full trading key would be a security liability. |
| **Sleeper** | Public API (`api.sleeper.app/v1`): look up the username, then their leagues, rosters and weekly matchups with starters and points | Free, no login. Build before next NFL season. |
| **ESPN** | Unofficial API; private leagues need the user's login cookies | Fragile, so optional. Use manual import for this season if wanted. |
| **Sports odds + results** | Paid provider, called by scheduled jobs: odds at pick time, closing lines, final scores | Candidates: The Odds API, OpticOdds, SportsDataIO. Compare price and coverage (concept.md open decision 2). |
| **Stock prices** | Market-data API for prices at pick time and benchmark returns | Many have free or cheap tiers (e.g. Polygon, Alpaca). |
| **Brokerages** | SnapTrade or Plaid (read-only) | Later phase; cost per connected account. |
| **Sportsbooks** | SharpSports BetLink | Later phase; needs a sales call for pricing. |

## Repo layout (after scaffolding)

```
docs/                      Concept, MVP spec, architecture, scoring
src/app/                   Pages and server routes (Next.js)
src/lib/ranking/           Ranking engine (pure TypeScript + tests)
src/lib/scoring/           CLV, excess return, fantasy metrics (+ tests)
src/lib/integrations/      Polymarket, Kalshi, Sleeper, odds provider clients
supabase/migrations/       Database schema (the tables above, as SQL)
```

## Accounts the team needs to create

- **Supabase** (free): create a project for the database and logins.
- **Vercel** (free): connect it to this GitHub repo for automatic deploys.
- **Later:** a sports odds provider and a stock data provider, both with API keys. Keys go in Vercel's environment settings, **never in the repo**.
