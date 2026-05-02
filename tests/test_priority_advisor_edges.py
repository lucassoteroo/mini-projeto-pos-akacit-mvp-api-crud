from app.services import priority_advisor as pa


def test_parse_iso_invalid_returns_none():
    assert pa._parse_iso("not-a-date") is None


def test_heuristic_importance_parsing_exception():
    # pass a non-convertible importance to trigger the exception path
    task = {"metadata": {"importance": {"bad": "obj"}}}
    # should not raise
    score = pa._heuristic_score(task)
    assert isinstance(score, float)
