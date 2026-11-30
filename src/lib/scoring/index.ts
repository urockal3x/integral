/**
 * Skill metrics from docs/scoring.md. Pure functions; grading jobs call these and store
 * the results in skill_records, which the ranking engine reads.
 */

/** American odds → implied probability. −110 → 0.5238, +110 → 0.4762. */
export function americanToProbability(odds: number): number {
  if (!Number.isFinite(odds) || Math.abs(odds) < 100) {
    throw new RangeError(`American odds must be <= -100 or >= +100, got ${odds}`);
  }
  return odds < 0 ? -odds / (-odds + 100) : 100 / (odds + 100);
}

/** Fair (no-vig) probability of one side, given both sides' closing American odds. */
export function noVigProbability(sideOdds: number, otherSideOdds: number): number {
  const p = americanToProbability(sideOdds);
  const q = americanToProbability(otherSideOdds);
  return p / (p + q);
}

/**
 * Sports closing line value: fair closing probability / probability implied by the price you got, minus 1.
 * Example: bet at −110, closes −130 / +110 → +3.6%.
 */
export function sportsClv(betOdds: number, closingSideOdds: number, closingOtherSideOdds: number): number {
  return noVigProbability(closingSideOdds, closingOtherSideOdds) / americanToProbability(betOdds) - 1;
}

/**
 * Prediction-market CLV in probability points: last price before resolution minus your entry price
 * (both 0–1, for the side you bought). Buying at 0.41 that trades at 0.55 before close → +0.14.
 */
export function predictionMarketClv(entryPrice: number, closingPrice: number): number {
  for (const p of [entryPrice, closingPrice]) {
    if (!(p >= 0 && p <= 1)) throw new RangeError(`Prices must be between 0 and 1, got ${p}`);
  }
  return closingPrice - entryPrice;
}

/** Mean squared error of stated probabilities vs. outcomes (1 = happened, 0 = didn't). */
export function brierScore(forecasts: readonly { probability: number; outcome: 0 | 1 }[]): number {
  if (forecasts.length === 0) throw new RangeError("Need at least one forecast");
  return forecasts.reduce((acc, f) => acc + (f.probability - f.outcome) ** 2, 0) / forecasts.length;
}

export interface Summary {
  n: number;
  mean: number;
  stdDev: number;
}

/** Mean and sample standard deviation of per-pick metric values. */
export function summarize(values: readonly number[]): Summary {
  const n = values.length;
  if (n === 0) return { n: 0, mean: 0, stdDev: 0 };
  const mean = values.reduce((a, b) => a + b, 0) / n;
  const variance = n > 1 ? values.reduce((acc, v) => acc + (v - mean) ** 2, 0) / (n - 1) : 0;
  return { n, mean, stdDev: Math.sqrt(variance) };
}

/** 95% range for the true average: mean ± 1.96 × stdDev / √n. */
export function confidenceInterval95({ n, mean, stdDev }: Summary): { low: number; high: number } {
  if (n === 0) return { low: 0, high: 0 };
  const half = (1.96 * stdDev) / Math.sqrt(n);
  return { low: mean - half, high: mean + half };
}

/** Fantasy: points your starters scored ÷ points of the best possible lineup from your roster. */
export function lineupEfficiency(starterPoints: number, optimalPoints: number): number {
  if (optimalPoints <= 0) return 0;
  return starterPoints / optimalPoints;
}

/**
 * Fantasy start/sit edge: among decisions where you went against consensus,
 * the share you got right, minus 50% (so 0 = no edge).
 */
export function startSitEdge(contrarianDecisions: number, contrarianCorrect: number): number {
  if (contrarianDecisions <= 0) return 0;
  return contrarianCorrect / contrarianDecisions - 0.5;
}
