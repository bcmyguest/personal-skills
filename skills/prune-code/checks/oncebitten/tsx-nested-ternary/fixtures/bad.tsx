export function Badge({ score }: { score: number }) {
  return <span>{score > 80 ? "high" : score > 40 ? "mid" : "low"}</span>;
}
