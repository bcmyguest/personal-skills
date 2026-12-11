def retry_delay(attempt):
    # The upstream API rate-limits bursts, so we back off.
    # We tried a fixed delay first but it caused thundering herds.
    # Exponential backoff with a cap was chosen after discussion.
    return min(2**attempt, 60)
