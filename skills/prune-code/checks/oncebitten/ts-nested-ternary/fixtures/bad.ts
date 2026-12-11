export const label = (score: number): string =>
  score > 80 ? "high" : score > 40 ? "mid" : "low";
