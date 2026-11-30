# Integral — Concept & Planning Document

*Last updated: 2026-11-29. Working document for Alex and friend.*

---

## 1. The Idea

**Integral** is an app / website / social network built around **verified performance**. It tracks and shows users' results across **stocks, sports betting, prediction markets, and fantasy sports**, and promotes the people who are genuinely good at it ("sharps"). Other users can follow ("tail") them.

**Positioning:** a *sharp-focused* social platform where reputation is earned through a verified, cross-market track record, not through follower counts or loud takes.

**Why "Integral":** it suggests integrity (verified, no bots, skin in the game) and an integrated record across every market.

---

## 2. Founding Decisions (what you've told me)

| Topic | Decision |
|---|---|
| Audience | **US users only.** Not strictly region-based feeds. |
| Content integrity | Still ban **bots, AI-generated content, and unoriginal content.** |
| Core data | Stock market, sports market / sports betting, and prediction markets (Polymarket-style). |
| Sharps | Proven sharps get **more exposure** naturally. |
| Fade idea | Poor performers promoted on the "opposite end" so others can fade them. |
| Tailing | Users can tail sharps. |
| Fantasy | Integrate **fantasy football and fantasy basketball** stats in-app. |
| Pikkit | Don't depend on it. Build or integrate the underlying data sources instead. |
| Repo | **Start from scratch** with a fresh git repo connected to GitHub. The old local `integral` folder is from months ago under a different plan. |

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

**The gap Integral can own:** one verified identity and track record across stocks, sports, prediction markets and fantasy, on a platform where every account is a verified human.

---

## 4. Feature List

### 4.1 Trust & identity
- Verified humans only; bot and AI-account bans
- Ban AI-generated and unoriginal content (e.g. copied picks and reposted takes)
- US users only
- **Written thesis required** on every pick (also helps enforce the anti-AI and anti-spam rules)
- Picks **timestamped before the event starts**, so they can't be backdated

### 4.2 Connected accounts & verified track record
- **Prediction markets:** Polymarket (wallet signature gives a full on-chain history) and Kalshi (API)
- **Brokerages:** read-only positions and trades through an aggregator (SnapTrade or Plaid)
- **Sportsbooks:** bet-sync through a third-party provider (e.g. SharpSports BetLink); fallback is screenshot/OCR or manual entry
- **Fantasy leagues:** football and basketball (platform to be decided; see §6)
- **Mandatory linking of all accounts** so users can't hide losing accounts
- **Unified track record** across every market on one profile
- **Paper track records:** newcomers build a verified, timestamped record with no real money

### 4.3 Ranking & discovery
- Rank on **skill, not raw profit**:
  - Sports: closing line value (CLV)
  - Stocks: risk-adjusted returns
  - Prediction markets: calibration (Brier score)
- Show **sample sizes and confidence ranges**
- **More exposure for proven sharps**, possibly with delayed publishing so their edge isn't destroyed
- **"Hall of Fade":** opt-in, with transparent stats on how fading actually performed
- Honest **tail-performance stats** (what followers would have made, including slippage)

### 4.4 Tailing & monetization
- **Tail via deep link** that opens the sportsbook with the bet slip prefilled (no auto-betting)
- **Sportsbook affiliate revenue** (typically the largest revenue line)
- Possible paid picks from sharps (**needs legal review first**)

### 4.5 Fantasy & sports stats
- Link fantasy football and fantasy basketball leagues
- Custom scoring engine, since leagues use custom scoring (e.g. PPR, 6-point passing TDs)
- Fantasy track record: draft grades, waiver and trade results, start/sit accuracy, projections vs. actuals
- Player stats feed in-app

---

## 5. Feasibility by Data Source

| Source | Difficulty | Notes |
|---|---|---|
| **Polymarket** | Easiest | On-chain data; user proves wallet ownership with a signed message. |
| **Kalshi** | Easy | Has an API. |
| **Brokerages** | Moderate | SnapTrade or Plaid provide read-only data; cost per connected account. Auto-copying trades pulls in securities regulation, so avoid it. |
| **Sportsbooks** | Hard | No public consumer-account APIs at DraftKings, FanDuel, etc. Use a bet-sync vendor. Brittle and varies by state. |
| **Fantasy** | Easy to moderate | Sleeper has a free public read API; ESPN is unofficial; Yahoo needs OAuth. |

### Pikkit and its alternatives
- No public Pikkit API or developer program found; it's also a direct competitor.
- Pikkit itself uses OpticOdds for odds and bet-tracking data.
- **SharpSports (BetLink)** is a Plaid-style API returning account balance and bet history through a hosted linking UI. It's the most direct route to sportsbook sync. SportsDataIO also resells it as a widget.
- Pricing for SharpSports and OpticOdds needs a sales conversation. Check it before committing.
- Manual or screenshot entry covers sportsbooks in the MVP.

---

## 6. Open Decisions

1. **Launch market:** recommended order is prediction markets first, fantasy second, then brokerages, then sportsbooks.
2. **Fantasy platform:** which platform your football and basketball leagues use (Sleeper is easiest).
3. **Can sharps charge for picks?** Needs legal input.
4. **Sharp visibility:** immediate vs. delayed posting.
5. **Fade feature:** keep as an opt-in novelty, or drop it.
6. **Stack:** not yet chosen.

---

## 7. Risks & Problems to Solve

**Sharps may not want to be here.** Real sharps get limited by sportsbooks, and public tailing moves lines and erodes their edge. Mitigate with delayed posts, or by promoting "sharp-adjacent" users rather than only the very top.

**Skill vs. luck.** Profit rankings mostly surface lucky people. Use CLV, risk-adjusted returns and calibration, and show sample sizes.

**Gaming the system.** Users can hide losing accounts and link only winners. Require all accounts to be linked and timestamp picks before events.

**The fade idea is the weakest part.**
- In efficient markets, losers mostly lose to the vig, not to predictable mistakes. Betting the opposite side still pays the vig, so fading doesn't reliably win.
- Only extreme, large-sample negative records might carry real signal.
- It's ethically touchy to promote people for losing money to a gambling audience.
- The Inverse Cramer ETF was a great meme and didn't last.
- Better as a funny, opt-in feature with honest stats.

**Cold start.** A network of sharps is empty without sharps, and sharps won't come without followers. Paper track records and fantasy help bring in non-gamblers first.

**Legal & platform.**
- Investment-adviser rules if users recommend trades or sell picks
- State gambling-advertising rules
- Apple and Google gambling-related app policies
- Securities rules if the app ever executes trades for others
- Read all of these before launch, and talk to a lawyer

---

## 8. Ways to Make Integral Stand Out

1. **"Skin in the game" as the brand:** you can only post a take on a topic where you have a verified position or record.
2. **Rank on process, not P&L:** luck-adjusted rankings differentiate you from every capper site.
3. **Paper track records:** solves cold start and softens responsible-gambling concerns.
4. **Honest tail performance:** show when sharps' picks don't hold up for followers.
5. **Required thesis:** quality control and a natural filter against AI spam.
6. **Launch narrow:** prediction markets first, then expand.

---

## 9. Repo Setup (fresh start)

Back up the old folder rather than deleting it:

```bash
mv ~/integral ~/integral-old
mkdir ~/integral && cd ~/integral
git init -b main
echo "# Integral" > README.md
git add . && git commit -m "Initial commit"
gh repo create integral --private --source=. --push
```

Without the GitHub CLI: create an empty private repo on github.com, then:

```bash
git remote add origin <repo-url>
git push -u origin main
```

---

## 10. Suggested Next Steps

1. Pick the launch market and the fantasy platform.
2. Get SharpSports and OpticOdds pricing, if sportsbook sync is in scope early.
3. Create the repo and commit this document as `docs/concept.md`.
4. Write a one-page MVP spec: sign-up and human verification, one linked account type, profile with verified record, feed with thesis-required posts.
5. Book a short consult with a lawyer before any monetization or paid-picks feature.
6. Choose a tech stack and draft the data model (users, linked accounts, positions/bets, picks, theses, rankings).

---

*Sources for the vendor research: Pikkit's App Store listing, OpticOdds' Pikkit case study, SharpSports' product pages, and SportsDataIO's bet tracker guide. Check current pricing and terms directly.*
