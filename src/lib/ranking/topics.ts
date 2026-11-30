import type { Market, Topic } from "./types";

export const MARKETS: readonly { id: Market; label: string }[] = [
  { id: "sports", label: "Sports" },
  { id: "prediction", label: "Prediction Markets" },
  { id: "stocks", label: "Stocks" },
  { id: "fantasy", label: "Fantasy" },
];

/** Starting topic list. In the app this will live in the `topics` database table. */
export const TOPICS: readonly Topic[] = [
  { id: "nfl", name: "NFL", market: "sports" },
  { id: "nba", name: "NBA", market: "sports" },
  { id: "mlb", name: "MLB", market: "sports" },
  { id: "nhl", name: "NHL", market: "sports" },
  { id: "ncaaf", name: "College Football", market: "sports" },
  { id: "ncaab", name: "College Basketball", market: "sports" },
  { id: "soccer", name: "Soccer", market: "sports" },
  { id: "politics", name: "Politics", market: "prediction" },
  { id: "macro", name: "Macro & Fed", market: "prediction" },
  { id: "crypto", name: "Crypto", market: "prediction" },
  { id: "ai-semis", name: "AI & Semis", market: "stocks" },
  { id: "biotech", name: "Biotech", market: "stocks" },
  { id: "energy", name: "Energy & Commodities", market: "stocks" },
  { id: "fantasy-football", name: "Fantasy Football", market: "fantasy" },
  { id: "fantasy-basketball", name: "Fantasy Basketball", market: "fantasy" },
];

export const TOPICS_BY_ID: ReadonlyMap<string, Topic> = new Map(TOPICS.map((t) => [t.id, t]));

export function isMarket(value: unknown): value is Market {
  return MARKETS.some((m) => m.id === value);
}
