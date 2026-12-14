def build(rows):
    return [row.summary() for row in rows]


class Session:
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False
