import pytest


@pytest.mark.parametrize(("text", "year"), [("2024-01-02", 2024), ("1999-12-31", 1999)])
def test_parse_date(text, year):
    assert parse(text).year == year


def test_parse_rejects_garbage():
    assert parse("not a date") is None
