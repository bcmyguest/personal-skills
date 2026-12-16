export function label(score: number): string {
  if (score > 80) return "high";
  return score > 40 ? "mid" : "low";
}
