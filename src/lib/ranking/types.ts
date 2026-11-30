/** The four markets Integral covers. Each topic belongs to exactly one. */
export type Market = "sports" | "prediction" | "stocks" | "fantasy";

export interface Topic {
  id: string;
  name: string;
  market: Market;
}

/**
 * The per-topic skill metric a record is measured in. See docs/scoring.md.
 * Every metric is centered so that 0 means "no edge".
 */
export type SkillMetric =
  | "clv" // sports and prediction markets: average closing line value (0.021 = +2.1%)
  | "excess_return" // stocks: average return minus benchmark over the same period
  | "start_sit_edge" // fantasy: contrarian start/sit hit rate minus 50%
  | "roi"; // fallback for imported positions without closing prices

/** A user's verified record in one topic. This is what the ranking engine reads. */
export interface SkillRecord {
  userId: string;
  topicId: string;
  metric: SkillMetric;
  /** Number of graded picks/positions behind this record. */
  n: number;
  mean: number;
  stdDev: number;
  /** Brier score from picks that stated a probability (0 = perfect, 0.25 = coin flip). */
  brier?: number | null;
  /** How many picks the Brier score is based on. */
  brierN?: number;
}

/** Predicted probability (0–1) of each action a viewer might take on a post. */
export interface EngagementEstimate {
  like: number;
  reply: number;
  mutualReply: number;
  repost: number;
  quote: number;
  copyLink: number;
  dwell2m: number;
  notInterested: number;
  report: number;
}

/** A graded prediction attached to a post. Locked once posted. */
export interface Pick {
  selection: string; // e.g. "Chiefs -3.5", "Yes", "Long NVDA"
  marketLabel: string; // e.g. "Chiefs vs. Bills", "Kalshi: Fed holds in March"
  /** Price captured by the server at posting time, never typed by the user. */
  priceAtPost: string;
  thesis: string;
  postedAt: Date;
  /** When followers can see it (postedAt + the sharp's chosen delay). */
  visibleAt: Date;
  isLive: boolean;
  statedProbability?: number | null;
}

export interface Post {
  id: string;
  authorId: string;
  topicId: string;
  body: string;
  createdAt: Date;
  engagement?: EngagementEstimate;
  pick?: Pick | null;
}

export interface RankingContext {
  /** The person viewing the feed (null when signed out). */
  viewerId: string | null;
  followingIds: ReadonlySet<string>;
  skillRecords: readonly SkillRecord[];
  now: Date;
  /** Feed tab. Defaults to "all". */
  market?: Market | "all";
  /** Optional topic filter within the tab. */
  topicId?: string;
  limit?: number;
}

export interface ScoreBreakdown {
  engagementScore: number;
  /** Shrunk topic skill (0 = no edge or no record). */
  skill: number;
  confidence: number;
  sampleSize: number;
  skillMultiplier: number;
  diversityFactor: number;
  outOfNetworkFactor: number;
  inNetwork: boolean;
}

export interface RankedPost {
  post: Post;
  score: number;
  breakdown: ScoreBreakdown;
  /** The author's record in this post's topic, if any. */
  record: SkillRecord | null;
}
