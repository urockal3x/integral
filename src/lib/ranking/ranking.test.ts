import { describe, expect, it } from "vitest";
import {
  DEFAULT_WEIGHTS,
  rankFeed,
  topicSkill,
  type EngagementEstimate,
  type Post,
  type RankingContext,
  type SkillRecord,
} from "./index";

const NOW = new Date("2026-12-01T18:00:00Z");
const hoursAgo = (h: number) => new Date(NOW.getTime() - h * 3_600_000);

const QUALITY: EngagementEstimate = {
  like: 0.06, reply: 0.03, mutualReply: 0.01, repost: 0.02, quote: 0.02,
  copyLink: 0.03, dwell2m: 0.1, notInterested: 0.002, report: 0.0001,
};
const BAIT: EngagementEstimate = {
  like: 0.2, reply: 0.05, mutualReply: 0.005, repost: 0.05, quote: 0.015,
  copyLink: 0.01, dwell2m: 0.04, notInterested: 0.012, report: 0.0008,
};

function post(id: string, authorId: string, topicId: string, extra: Partial<Post> = {}): Post {
  return { id, authorId, topicId, body: id, createdAt: hoursAgo(1), engagement: QUALITY, ...extra };
}

function record(userId: string, topicId: string, mean: number, n: number, extra: Partial<SkillRecord> = {}): SkillRecord {
  return { userId, topicId, metric: "clv", n, mean, stdDev: 0.06, ...extra };
}

function ctx(extra: Partial<RankingContext> = {}): RankingContext {
  return { viewerId: "viewer", followingIds: new Set(), skillRecords: [], now: NOW, ...extra };
}

describe("rankFeed", () => {
  it("ranks a proven sharp above higher-engagement bait from a losing account", () => {
    const posts = [post("sharp", "sharp", "nfl"), post("bait", "hype", "nfl", { engagement: BAIT })];
    const records = [record("sharp", "nfl", 0.03, 200), record("hype", "nfl", -0.04, 150)];
    const ranked = rankFeed(posts, ctx({ skillRecords: records }));

    expect(ranked.map((r) => r.post.id)).toEqual(["sharp", "bait"]);
    expect(ranked[0].breakdown.skillMultiplier).toBeGreaterThan(2);
    expect(ranked[1].breakdown.skillMultiplier).toBeLessThan(0.5);
  });

  it("gives no boost outside the author's verified topic", () => {
    const posts = [post("nfl", "a", "nfl"), post("nba", "a", "nba")];
    const ranked = rankFeed(posts, ctx({ followingIds: new Set(["a"]), skillRecords: [record("a", "nfl", 0.04, 300)] }));
    const byId = Object.fromEntries(ranked.map((r) => [r.post.id, r]));

    expect(byId.nfl.breakdown.skillMultiplier).toBeGreaterThan(2);
    expect(byId.nba.breakdown.skillMultiplier).toBe(1);
    expect(byId.nba.record).toBeNull();
  });

  it("doesn't let a short hot streak beat a long proven record", () => {
    const posts = [post("streak", "streak", "nba"), post("proven", "proven", "nba")];
    const records = [record("streak", "nba", 0.1, 5), record("proven", "nba", 0.03, 300)];
    const ranked = rankFeed(posts, ctx({ skillRecords: records }));
    expect(ranked[0].post.id).toBe("proven");
  });

  it("ranks the better-calibrated forecaster higher at equal CLV", () => {
    const posts = [post("cal", "cal", "macro"), post("lucky", "lucky", "macro")];
    const records = [
      record("cal", "macro", 0.02, 80, { brier: 0.12, brierN: 40 }),
      record("lucky", "macro", 0.02, 80, { brier: 0.3, brierN: 40 }),
    ];
    const ranked = rankFeed(posts, ctx({ skillRecords: records }));
    expect(ranked[0].post.id).toBe("cal");
    expect(ranked[0].breakdown.skillMultiplier).toBeGreaterThan(ranked[1].breakdown.skillMultiplier);
  });

  it("shrinks small samples: n = k gives 50% confidence", () => {
    const { confidence } = topicSkill(record("a", "nfl", 0.03, 10), DEFAULT_WEIGHTS);
    expect(confidence).toBeCloseTo(0.5, 10);
  });

  it("drops posts older than 48 hours and duplicates", () => {
    const posts = [post("fresh", "a", "nfl"), post("stale", "a", "nfl", { createdAt: hoursAgo(49) }), post("fresh", "a", "nfl")];
    expect(rankFeed(posts, ctx()).map((r) => r.post.id)).toEqual(["fresh"]);
  });

  it("keeps ordinary posts, including live commentary, with no pick", () => {
    const ranked = rankFeed([post("td", "a", "nfl", { body: "TOUCHDOWN!!", createdAt: hoursAgo(0.01) })], ctx());
    expect(ranked).toHaveLength(1);
    expect(ranked[0].post.pick).toBeUndefined();
  });

  it("hides a delayed pick from others until it becomes visible, but shows it to its author", () => {
    const delayed = post("delayed", "sharp", "nfl", {
      pick: {
        selection: "Chiefs -3.5", marketLabel: "Chiefs vs. Bills", priceAtPost: "-110",
        thesis: "Bills secondary is banged up and the Chiefs' pass rush is healthy.",
        postedAt: hoursAgo(0.25), visibleAt: new Date(NOW.getTime() + 45 * 60_000), isLive: false,
      },
    });
    expect(rankFeed([delayed], ctx({ viewerId: "someone" }))).toHaveLength(0);
    expect(rankFeed([delayed], ctx({ viewerId: "sharp" }))).toHaveLength(1);
    expect(rankFeed([delayed], ctx({ viewerId: "someone", now: new Date(NOW.getTime() + 3_600_000) }))).toHaveLength(1);
  });

  it("filters by market tab and topic", () => {
    const posts = [post("nfl", "a", "nfl"), post("fed", "b", "macro"), post("ff", "c", "fantasy-football")];
    expect(rankFeed(posts, ctx({ market: "sports" })).map((r) => r.post.id)).toEqual(["nfl"]);
    expect(rankFeed(posts, ctx({ market: "all" }))).toHaveLength(3);
    expect(rankFeed(posts, ctx({ topicId: "macro" })).map((r) => r.post.id)).toEqual(["fed"]);
  });

  it("decays repeat posts from the same author", () => {
    const posts = [post("one", "a", "nfl"), post("two", "a", "nfl", { createdAt: hoursAgo(2) })];
    const ranked = rankFeed(posts, ctx({ followingIds: new Set(["a"]) }));
    expect(ranked[0].breakdown.diversityFactor).toBe(1);
    expect(ranked[1].breakdown.diversityFactor).toBeCloseTo(0.65, 10);
  });

  it("discounts out-of-network posts unless the author is skilled enough to break through", () => {
    const posts = [post("stranger", "stranger", "nfl"), post("star", "star", "nfl")];
    const ranked = rankFeed(posts, ctx({ skillRecords: [record("star", "nfl", 0.03, 300)] }));
    const byId = Object.fromEntries(ranked.map((r) => [r.post.id, r]));
    expect(byId.stranger.breakdown.outOfNetworkFactor).toBe(0.75);
    expect(byId.star.breakdown.outOfNetworkFactor).toBe(1);
  });

  it("respects the limit", () => {
    const posts = ["a", "b", "c"].map((id) => post(id, id, "nfl"));
    expect(rankFeed(posts, ctx({ limit: 2 }))).toHaveLength(2);
  });
});
