def retry_delay(attempt):
    # Upstream rate-limits bursts; see docs/adr/0007-backoff.md.
    return min(2**attempt, 60)
