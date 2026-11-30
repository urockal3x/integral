import type { EngagementEstimate, Post, SkillRecord } from "@/lib/ranking";

/**
 * Made-up data for the demo feed until the database exists. Every account here is fictional.
 */

export interface SampleAuthor {
  id: string;
  handle: string;
  name: string;
}

const QUALITY: EngagementEstimate = {
  like: 0.08, reply: 0.04, mutualReply: 0.02, repost: 0.03, quote: 0.03,
  copyLink: 0.04, dwell2m: 0.14, notInterested: 0.002, report: 0.0001,
};
const SOLID: EngagementEstimate = {
  like: 0.06, reply: 0.03, mutualReply: 0.015, repost: 0.02, quote: 0.02,
  copyLink: 0.03, dwell2m: 0.11, notInterested: 0.002, report: 0.0001,
};
const BAIT: EngagementEstimate = {
  like: 0.2, reply: 0.06, mutualReply: 0.005, repost: 0.05, quote: 0.02,
  copyLink: 0.01, dwell2m: 0.04, notInterested: 0.015, report: 0.001,
};
const HYPE_LIVE: EngagementEstimate = {
  like: 0.18, reply: 0.05, mutualReply: 0.02, repost: 0.04, quote: 0.01,
  copyLink: 0.005, dwell2m: 0.02, notInterested: 0.003, report: 0.0001,
};

export const SAMPLE_AUTHORS: readonly SampleAuthor[] = [
  { id: "u_gridiron", handle: "@GridironEdge", name: "Dana Ruiz" },
  { id: "u_rates", handle: "@RatesOracle", name: "Elena Vance" },
  { id: "u_silicon", handle: "@SiliconAlpha", name: "Marcus Chen" },
  { id: "u_waiver", handle: "@WaiverWizard", name: "Sam Okafor" },
  { id: "u_hoops", handle: "@PaintTouches", name: "Jordan Lee" },
  { id: "u_hype", handle: "@ViralCallsDaily", name: "Viral Calls" },
];

export const SAMPLE_VIEWER_FOLLOWS: ReadonlySet<string> = new Set(["u_rates", "u_hoops"]);

export const SAMPLE_RECORDS: readonly SkillRecord[] = [
  { userId: "u_gridiron", topicId: "nfl", metric: "clv", n: 214, mean: 0.021, stdDev: 0.06 },
  { userId: "u_gridiron", topicId: "nba", metric: "clv", n: 18, mean: -0.012, stdDev: 0.07 },
  { userId: "u_rates", topicId: "macro", metric: "clv", n: 96, mean: 0.045, stdDev: 0.09, brier: 0.14, brierN: 41 },
  { userId: "u_silicon", topicId: "ai-semis", metric: "excess_return", n: 79, mean: 0.052, stdDev: 0.11 },
  { userId: "u_waiver", topicId: "fantasy-football", metric: "start_sit_edge", n: 64, mean: 0.12, stdDev: 0.5 },
  { userId: "u_hoops", topicId: "nba", metric: "clv", n: 37, mean: 0.008, stdDev: 0.06 },
  { userId: "u_hype", topicId: "nfl", metric: "clv", n: 151, mean: -0.038, stdDev: 0.07 },
  { userId: "u_hype", topicId: "ai-semis", metric: "excess_return", n: 62, mean: -0.06, stdDev: 0.2 },
];

export function buildSamplePosts(now: Date): Post[] {
  const ago = (hours: number) => new Date(now.getTime() - hours * 3_600_000);
  const later = (minutes: number) => new Date(now.getTime() + minutes * 60_000);

  return [
    {
      id: "s1",
      authorId: "u_gridiron",
      topicId: "nfl",
      createdAt: ago(2.5),
      engagement: QUALITY,
      body: "Bills' top two corners are out and the Chiefs' tackles are healthy again. Market hasn't caught up.",
      pick: {
        selection: "Chiefs -3.5",
        marketLabel: "Chiefs vs. Bills",
        priceAtPost: "-110",
        thesis: "Two starting corners out for Buffalo; KC's pass protection is back to full strength.",
        postedAt: ago(2.5),
        visibleAt: ago(1.5),
        isLive: false,
      },
    },
    {
      id: "s2",
      authorId: "u_hype",
      topicId: "nfl",
      createdAt: ago(1.2),
      engagement: BAIT,
      body: "LOCK OF THE CENTURY 🔒🔒 Bills ML, smash that like if you're tailing!! 10-0 run incoming",
    },
    {
      id: "s3",
      authorId: "u_rates",
      topicId: "macro",
      createdAt: ago(3.1),
      engagement: QUALITY,
      body: "Core services disinflation is running ahead of the Fed's own projections. A March cut is more likely than the market thinks.",
      pick: {
        selection: "No",
        marketLabel: "Kalshi: Fed holds rates at March FOMC",
        priceAtPost: "22¢",
        thesis: "Services ex-housing has printed below 3% annualized for three months running.",
        postedAt: ago(3.1),
        visibleAt: ago(2.1),
        isLive: false,
        statedProbability: 0.35,
      },
    },
    {
      id: "s4",
      authorId: "u_hoops",
      topicId: "nba",
      createdAt: ago(0.1),
      engagement: HYPE_LIVE,
      body: "WHAT A DUNK 🔥 the building is shaking",
    },
    {
      id: "s5",
      authorId: "u_silicon",
      topicId: "ai-semis",
      createdAt: ago(5),
      engagement: SOLID,
      body: "Packaging capacity checks point to another HBM-driven beat next quarter.",
      pick: {
        selection: "Long TSM",
        marketLabel: "TSM vs. SMH, 20 trading days",
        priceAtPost: "$212.40",
        thesis: "CoWoS capacity is sold out through mid-year and pricing is firming.",
        postedAt: ago(5),
        visibleAt: ago(4),
        isLive: false,
      },
    },
    {
      id: "s6",
      authorId: "u_waiver",
      topicId: "fantasy-football",
      createdAt: ago(7),
      engagement: SOLID,
      body: "Start the rookie over the veteran this week. Snap share jumped to 78% and the matchup is a sieve against slot receivers.",
    },
    {
      id: "s7",
      authorId: "u_gridiron",
      topicId: "nba",
      createdAt: ago(4),
      engagement: SOLID,
      body: "Not my sport, but the Celtics' bench minutes look unsustainable to me.",
    },
    {
      id: "s8",
      authorId: "u_gridiron",
      topicId: "nfl",
      createdAt: ago(0.2),
      engagement: QUALITY,
      body: "Another side for Sunday, posting now; followers see it in 45 minutes.",
      pick: {
        selection: "Under 47.5",
        marketLabel: "Packers vs. Bears",
        priceAtPost: "-108",
        thesis: "Wind forecast is 20+ mph and both offenses lean on the deep ball.",
        postedAt: ago(0.2),
        visibleAt: later(45),
        isLive: false,
      },
    },
    {
      id: "s9",
      authorId: "u_hype",
      topicId: "ai-semis",
      createdAt: ago(0.8),
      engagement: BAIT,
      body: "NVDA to $500 by Friday!!! Guaranteed 10x, don't miss out 🚀🚀🚀",
    },
  ];
}
