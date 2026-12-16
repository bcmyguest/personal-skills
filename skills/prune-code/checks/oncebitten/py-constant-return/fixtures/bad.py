def reports_enabled() -> bool:
    return True


def build(rows):
    if reports_enabled():
        return [row.summary() for row in rows]
    return []
