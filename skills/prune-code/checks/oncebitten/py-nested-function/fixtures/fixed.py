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


def fetch(retry, statement):
    def read():
        return statement.run()

    return retry(read)


def submit(pool, rows):
    def job():
        return len(rows)

    return pool.submit(fn=job)


def tool_factory(name):
    def tool(query):
        return f"{name}: {query}"

    return tool


def register(app):
    @app.get("/health")
    def health():
        return "ok"
