export function retryDelay(attempt: number): number {
  // The upstream API rate-limits bursts, so we back off.
  // We tried a fixed delay first but it caused thundering herds.
  // Exponential backoff with a cap was chosen after discussion.
  // The cap keeps one request a minute.
  return Math.min(2 ** attempt, 60);
}
