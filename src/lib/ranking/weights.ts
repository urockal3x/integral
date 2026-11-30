import type { EngagementEstimate, SkillMetric } from "./types";

export interface RankingWeights {
  /** Weight per predicted action, modeled on X's open-source ranking weights. */
  engagement: EngagementEstimate;
  /** How strongly topic skill moves the multiplier. */
  skillBoostStrength: number;
  /** Weight of calibration (Brier) relative to the main metric, before sample-size shrinkage. */
  calibrationWeight: number;
  /** Shrinkage constant: a record with k picks gets 50% confidence. */
  shrinkageK: number;
  /** 1.0 = skill in other topics never helps; lower values allow some spillover. */
  topicMatchStrictness: number;
  minMultiplier: number;
  maxMultiplier: number;
  /** Score factor for authors the viewer doesn't follow... */
  outOfNetworkDiscount: number;
  /** ...unless their skill multiplier is at least this high. */
  outOfNetworkBreakthrough: number;
  /** Each extra post from the same author is multiplied by this again. */
  authorDiversityDecay: number;
  maxAgeHours: number;
}

export const DEFAULT_WEIGHTS: RankingWeights = {
  engagement: {
    like: 0.5,
    reply: 13.5,
    mutualReply: 15.0,
    repost: 2.0,
    quote: 8.0,
    copyLink: 14.0,
    dwell2m: 3.5,
    notInterested: -37.0,
    report: -234.0,
  },
  skillBoostStrength: 1.5,
  calibrationWeight: 0.3,
  shrinkageK: 10,
  topicMatchStrictness: 1.0,
  minMultiplier: 0.15,
  maxMultiplier: 4.0,
  outOfNetworkDiscount: 0.75,
  outOfNetworkBreakthrough: 1.6,
  authorDiversityDecay: 0.65,
  maxAgeHours: 48,
};

/**
 * How big an edge counts as "elite" (normalized skill = 1.0) for each metric.
 * Sustained +3% CLV is elite in sports betting; other values are starting guesses to tune with real data.
 */
export const METRIC_SCALE: Record<SkillMetric, number> = {
  clv: 0.03,
  excess_return: 0.05,
  start_sit_edge: 0.1,
  roi: 0.3,
};
