class Backoff:
    #: Measured p95 recovery of the upstream API: 41 s.
    #: Source: docs/perf/2026-10-load-test.md, run 3.
    #: Rounded up to the next minute.
    cap_seconds = 60

    def delay(self, attempt):
        # Upstream rate-limits bursts; see docs/adr/0007-backoff.md.
        return min(2**attempt, self.cap_seconds)
