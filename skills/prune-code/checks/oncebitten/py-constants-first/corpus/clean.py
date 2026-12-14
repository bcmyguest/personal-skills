import functools

PAGE_SIZE = 50


def page(items, size=PAGE_SIZE):
    return items[:size]


@functools.cache
def search(query):
    return query


class SchemaCache:
    pass


TOOLS = (page, search)
TOOL_NAMES = frozenset(tool.__name__ for tool in TOOLS)
CACHE = SchemaCache()
