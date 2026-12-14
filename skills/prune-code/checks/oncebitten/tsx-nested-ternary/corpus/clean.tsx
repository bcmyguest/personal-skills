const LABELS = ["low", "mid", "high"];

export function Badge({ score }: { score: number }) {
  return <span>{LABELS[Number(score > 40) + Number(score > 80)]}</span>;
}
