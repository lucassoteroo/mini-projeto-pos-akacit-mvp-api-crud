from datetime import datetime, timedelta, timezone

from app.services import priority_advisor as pa


def iso(dt: datetime) -> str:
    return dt.replace(tzinfo=timezone.utc).isoformat().replace("+00:00", "Z")


def test_parse_iso_variants():
    now = datetime.now()
    s_naive = now.isoformat()
    s_z = now.replace(tzinfo=timezone.utc).isoformat().replace("+00:00", "Z")
    s_tz = now.replace(tzinfo=timezone.utc).isoformat()

    p1 = pa._parse_iso(s_naive)
    p2 = pa._parse_iso(s_z)
    p3 = pa._parse_iso(s_tz)

    assert p1 is not None and p1.tzinfo is not None
    assert p2 is not None and p2.tzinfo is not None
    assert p3 is not None and p3.tzinfo is not None


def test_heuristic_due_date_signals_and_priority_bias():
    # high priority + due within 12h -> high
    due_soon = iso(datetime.now(timezone.utc) + timedelta(hours=12))
    task = {"priority": "high", "due_date": due_soon}
    score = pa._heuristic_score(task)
    assert score >= 0.75
    assert pa._score_to_priority(score) == "high"

    # low priority alone -> low
    task2 = {"priority": "low"}
    score2 = pa._heuristic_score(task2)
    assert score2 < 0.4
    assert pa._score_to_priority(score2) == "low"


def test_heuristic_due_date_week_window_and_description_length():
    due_week = iso(datetime.now(timezone.utc) + timedelta(days=3))
    long_desc = "x" * 600
    task = {"due_date": due_week, "description": long_desc}
    score = pa._heuristic_score(task)
    # due in 3 days adds 0.12, long desc adds 0.05 -> expect >0.5
    assert score > 0.5


def test_importance_override_and_clamping():
    # moderate importance (5) -> +0.2 capped -> medium/high depending on other signals
    task = {"metadata": {"importance": 5}}
    score = pa._heuristic_score(task)
    assert score >= 0.7 - 1e-6

    # extreme negative importance clamps down but not below 0
    task2 = {"metadata": {"importance": -1000}}
    score2 = pa._heuristic_score(task2)
    assert 0.0 <= score2 <= 1.0


def test_choices_empty_falls_back(monkeypatch):
    # Simulate LLM returning 200 with empty choices
    class DummyResp:
        status_code = 200

        def json(self):
            return {"choices": []}

    class DummyClient:
        def __init__(self, timeout):
            pass

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc, tb):
            return False

        def post(self, *args, **kwargs):
            return DummyResp()

    class X:
        Client = lambda self, timeout: DummyClient(timeout)

    monkeypatch.setattr(pa, "httpx", X())
    adv = pa.PriorityAdvisor(openai_api_key="k")
    out = adv.suggest_priority(task={})
    assert out["source"] == "heuristic"
