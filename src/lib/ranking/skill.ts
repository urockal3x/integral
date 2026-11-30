import type { SkillRecord } from "./types";
import { METRIC_SCALE, type RankingWeights } from "./weights";

const COIN_FLIP_BRIER = 0.25;

export const clamp = (v: number, lo: number, hi: number) => Math.max(lo, Math.min(hi, v));

/** Sample-size shrinkage weight: n / (n + k). */
export function confidence(n: number, k: number): number {
  if (n <= 0) return 0;
  return n / (n + Math.max(1, k));
}

/** Brier score → skill: 1 = perfect, 0 = coin flip, negative = worse than a coin flip. */
export function calibrationSkill(brier: number): number {
  return clamp((COIN_FLIP_BRIER - brier) / COIN_FLIP_BRIER, -1, 1);
}

/** The record's average edge in units of "elite" for its metric, capped so one metric can't dominate. */
export function normalizedEdge(record: SkillRecord): number {
  return clamp(record.mean / METRIC_SCALE[record.metric], -1, 2.5);
}

/**
 * One number for how skilled this user is in this topic, shrunk toward 0 for small samples.
 * Calibration is blended in only when the user has picks with stated probabilities.
 */
export function topicSkill(record: SkillRecord, w: RankingWeights): { skill: number; confidence: number } {
  const conf = confidence(record.n, w.shrinkageK);
  let combined = normalizedEdge(record);

  const brierN = record.brierN ?? 0;
  if (record.brier != null && brierN > 0 && w.calibrationWeight > 0) {
    const calWeight = w.calibrationWeight * confidence(brierN, w.shrinkageK);
    combined = (combined + calWeight * calibrationSkill(record.brier)) / (1 + calWeight);
  }

  return { skill: conf * combined, confidence: conf };
}
