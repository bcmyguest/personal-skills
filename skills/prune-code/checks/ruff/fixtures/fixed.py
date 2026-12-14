def ratio(rows, limit):
    try:
        return rows[0] / limit
    except Exception:
        return 0
