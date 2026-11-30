import { describe, expect, it } from "vitest";
import {
  americanToProbability,
  brierScore,
  confidenceInterval95,
  lineupEfficiency,
  noVigProbability,
  predictionMarketClv,
  sportsClv,
  startSitEdge,
  summarize,
} from "./index";

describe("odds and CLV (docs/scoring.md §2 worked example)", () => {
  it("converts American odds to implied probability", () => {
    expect(americanToProbability(-110)).toBeCloseTo(0.5238, 4);
    expect(americanToProbability(110)).toBeCloseTo(0.4762, 4);
    expect(americanToProbability(-130)).toBeCloseTo(0.5652, 4);
  });

  it("rejects impossible odds", () => {
    expect(() => americanToProbability(50)).toThrow(RangeError);
  });

  it("removes the vig from a closing line", () => {
    expect(noVigProbability(-130, 110)).toBeCloseTo(0.5427, 4);
  });

  it("computes +3.6% CLV for -110 closing -130/+110", () => {
    expect(sportsClv(-110, -130, 110)).toBeCloseTo(0.036, 3);
  });

  it("computes negative CLV when the line moves against you", () => {
    expect(sportsClv(-130, -110, -110)).toBeLessThan(0);
  });

  it("computes prediction-market CLV in probability points", () => {
    expect(predictionMarketClv(0.41, 0.55)).toBeCloseTo(0.14, 10);
    expect(() => predictionMarketClv(41, 55)).toThrow(RangeError);
  });
});

describe("calibration", () => {
  it("averages squared errors", () => {
    expect(
      brierScore([
        { probability: 0.7, outcome: 1 },
        { probability: 0.2, outcome: 0 },
      ]),
    ).toBeCloseTo(0.065, 10);
  });

  it("scores a coin flip at 0.25", () => {
    expect(brierScore([{ probability: 0.5, outcome: 1 }])).toBeCloseTo(0.25, 10);
  });
});

describe("confidence ranges (docs/scoring.md §4 example)", () => {
  it("gives +1.3% to +2.9% for +2.1% CLV, sd 6%, n 214", () => {
    const { low, high } = confidenceInterval95({ n: 214, mean: 0.021, stdDev: 0.06 });
    expect(low).toBeCloseTo(0.013, 3);
    expect(high).toBeCloseTo(0.029, 3);
  });

  it("summarizes values with the sample standard deviation", () => {
    const s = summarize([1, 2, 3, 4]);
    expect(s.n).toBe(4);
    expect(s.mean).toBe(2.5);
    expect(s.stdDev).toBeCloseTo(1.2910, 4);
  });
});

describe("fantasy", () => {
  it("computes lineup efficiency", () => {
    expect(lineupEfficiency(112.4, 131.0)).toBeCloseTo(0.858, 3);
  });

  it("centers start/sit edge at zero", () => {
    expect(startSitEdge(20, 10)).toBe(0);
    expect(startSitEdge(20, 13)).toBeCloseTo(0.15, 10);
    expect(startSitEdge(0, 0)).toBe(0);
  });
});
