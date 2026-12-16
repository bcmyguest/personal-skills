def test_parse(case):
    if case.kind == "date":
        assert parse(case.text).year == 2024
    else:
        assert parse(case.text) is None
