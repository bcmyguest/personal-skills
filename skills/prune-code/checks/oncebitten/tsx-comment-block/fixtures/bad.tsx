export function Retry({ attempt }: { attempt: number }) {
  // The upstream API rate-limits bursts, so we back off.
  // We tried a fixed delay first but it caused thundering herds.
  // Exponential backoff with a cap was chosen after discussion.
  return <span>{Math.min(2 ** attempt, 60)}</span>;
}
