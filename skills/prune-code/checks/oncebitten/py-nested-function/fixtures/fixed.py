import functools


def taxed(row, rate):
    return row.amount * rate


def total(rows, rate):
    return sum(taxed(row, rate) for row in rows)


def logged(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        return func(*args, **kwargs)

    return wrapper
