# Integral MVP Spec

*Draft, 2026-11-29. What we build first. Background: [concept.md](concept.md). How: [architecture.md](architecture.md). Math: [scoring.md](scoring.md).*

## Goal

Prove the core loop: **people post picks → picks are locked and graded honestly → the feed pushes people with real skill in that topic → readers see better content than engagement bait.**

## Who it's for

US users who bet on sports, trade prediction markets or stocks, or play fantasy, and are tired of unverified "gurus".

## Milestone 1 — the core loop (web, mobile-friendly)

### Sign-up and identity
- Sign up with email or Google
- Phone (SMS) verification to post. This is our first anti-bot check.
- Confirm US residency (a checkbox for now; stronger checks later)

### Profiles
- Handle, name, bio, picture
- Record by market and topic: number of graded picks, skill metric with its 95% range, win/loss, ROI
- List of past picks (graded and pending)

### Posts
- Text posts in a topic, with no timing restrictions. Live commentary is fine.
- Optional **pick** on a post:
  - Choose the event (a game, a prediction market, or a stock ticker) and the selection
  - Required **thesis** (at least 20 characters)
  - Optional "my probability"
  - Live picks allowed
  - The server captures the price and timestamp, and the pick is locked after posting

### Pick visibility
- Proposal: the sharp chooses a delay per pick: **none, 15 min, 1 hour, or "at event start"**. The default is **1 hour, but never later than 15 minutes before the event starts**.
- Followers see the pick at `visible_at`, along with the **current price**, so they know if the line moved.
- "Tail performance" stats use the price when the pick became visible, so they reflect what a follower could actually get.

### Grading (scheduled jobs)
- Prediction markets: grade on resolution; CLV vs. the last price before close
- Stocks: excess return vs. a benchmark at 5 and 20 trading days
- Sports: needs the odds provider, so it may land in Milestone 2 depending on that decision. Until then, sports picks are graded by result only and marked "unverified price".

### Feed
- **For You**, ranked by the ranking engine (engagement × topic skill), with tabs **All** (default), **Sports**, **Prediction Markets**, **Stocks** and **Fantasy**, and topic filters within each
- **Following**, in time order
- Report button on every post

### Linked accounts
- Polymarket (wallet signature) and Kalshi, read-only. Imported positions count toward the record.

## Milestone 2

- Sports odds provider: honest sports pick locking, closing lines, CLV
- Sleeper fantasy: link a league; lineup efficiency and start/sit skill
- **Communities v1:** create or join a community; chat, thread and picks channels; members' picks auto-posted; roles and moderation

## Milestone 3

- Brokerages (SnapTrade) and sportsbook sync (SharpSports)
- Tail via deep link to the sportsbook
- Integral bot for Discord
- **Paid features** (on hold): paid picks for eligible sharps, instant-access subscriptions, paid communities. **All require a lawyer consult first.**

## Not in the MVP

Payments, native mobile apps (the website works on phones), automated AI-content detection (we use phone verification, required theses and reports first), ESPN fantasy import.

## How we'll know it works

- Users with **20+ graded picks** (the record is real)
- **Week-1 retention:** people come back to post and read
- **Share of feed impressions going to above-average-skill authors** vs. pure engagement ranking
- Engagement-bait posts (high likes, low dwell) get **less** reach than they would on an engagement-only feed
