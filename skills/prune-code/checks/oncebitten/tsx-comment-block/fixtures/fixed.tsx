export function Retry({ attempt }: { attempt: number }) {
  // Upstream rate-limits bursts; see docs/adr/0007-backoff.md.
  return <span>{Math.min(2 ** attempt, 60)}</span>;
}
