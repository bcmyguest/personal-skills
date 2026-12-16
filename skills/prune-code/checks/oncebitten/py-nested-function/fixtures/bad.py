def total(rows, rate):
    def taxed(row):
        return row.amount * rate

    return sum(taxed(row) for row in rows)
