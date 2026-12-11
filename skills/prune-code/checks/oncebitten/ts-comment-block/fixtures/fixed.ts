export function retryDelay(attempt: number): number {
  // Upstream rate-limits bursts; see docs/adr/0007-backoff.md.
  return Math.min(2 ** attempt, 60);
}
