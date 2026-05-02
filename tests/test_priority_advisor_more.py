import json

from app.services import priority_advisor as pa


def test_llm_score_non_numeric_falls_back(monkeypatch):
    # LLM returns JSON with non-numeric score
    # use a non-convertible string to force float() to raise
    content = json.dumps({"suggested_priority": "high", "score": "abc"})
    data = {"choices": [{"message": {"content": content}}]}

    class DummyResp:
        status_code = 200

        def json(self):
            return data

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
    # non-numeric score should cause fallback to heuristic
    assert out["source"] == "heuristic"


def test_llm_score_clamps(monkeypatch):
    # score > 1.0 should be clamped to 1.0 and returned as llm
    content = json.dumps({"suggested_priority": "high", "score": 2.5})
    data = {"choices": [{"message": {"content": content}}]}

    class DummyResp:
        status_code = 200

        def json(self):
            return data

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
    assert out["source"] == "llm"
    assert out["score"] == 1.0


def test_llm_embedded_invalid_json_falls_back(monkeypatch):
    # LLM returns a text with a {...} block that's invalid JSON -> should fall back
    content = "Here is a block: {not: invalid,} and some text"
    data = {"choices": [{"message": {"content": content}}]}

    class DummyResp:
        status_code = 200

        def json(self):
            return data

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
