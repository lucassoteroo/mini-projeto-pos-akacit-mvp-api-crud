import json
import pytest
from datetime import datetime, timedelta

from app.services.priority_advisor import PriorityAdvisor


def test_heuristic_priorities():
    advisor = PriorityAdvisor(openai_api_key=None)

    # high: strong importance + long description => pushes to >=0.75
    long_desc = "x" * 600
    task_high = {"title": "t", "description": long_desc, "metadata": {"importance": 8}}
    res = advisor.suggest_priority(task=task_high)
    assert res["source"] == "heuristic"
    assert res["suggested_priority"] == "high"

    # medium: default baseline score 0.5
    task_med = {"title": "t", "description": "short", "metadata": {}}
    res = advisor.suggest_priority(task=task_med)
    assert res["source"] == "heuristic"
    assert res["suggested_priority"] == "medium"

    # low: existing low priority bias
    task_low = {"title": "t", "priority": "low", "metadata": {}}
    res = advisor.suggest_priority(task=task_low)
    assert res["source"] == "heuristic"
    assert res["suggested_priority"] == "low"


def test_llm_success_parsing(monkeypatch):
    # Simulate a working httpx.Client that returns a JSON with choices
    class DummyResp:
        def __init__(self, payload):
            self._payload = payload

        @property
        def status_code(self):
            return 200

        def json(self):
            return self._payload

    class DummyClient:
        def __init__(self, timeout=None):
            pass

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc, tb):
            return False

        def post(self, *args, **kwargs):
            payload = {
                "choices": [
                    {"message": {"content": json.dumps({"suggested_priority": "high", "score": 0.9})}}
                ]
            }
            return DummyResp(payload)

    monkeypatch.setenv("OPENAI_API_KEY", "dummy")
    import app.services.priority_advisor as pa

    monkeypatch.setattr(pa, "httpx", pa.httpx)  # ensure module present
    monkeypatch.setattr(pa.httpx, "Client", DummyClient)

    advisor = PriorityAdvisor(openai_api_key="dummy")
    task = {"title": "t", "description": "ok", "metadata": {}}
    res = advisor.suggest_priority(task=task)
    assert res["source"] == "llm"
    assert res["suggested_priority"] == "high"


def test_llm_error_fallback(monkeypatch):
    # Simulate httpx.Client raising an exception to force fallback
    class BadClient:
        def __init__(self, timeout=None):
            pass

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc, tb):
            return False

        def post(self, *args, **kwargs):
            raise RuntimeError("network error")

    import app.services.priority_advisor as pa

    monkeypatch.setenv("OPENAI_API_KEY", "dummy")
    monkeypatch.setattr(pa, "httpx", pa.httpx)
    monkeypatch.setattr(pa.httpx, "Client", BadClient)

    advisor = PriorityAdvisor(openai_api_key="dummy")
    task = {"title": "t", "description": "ok", "metadata": {}}
    res = advisor.suggest_priority(task=task)
    # Should gracefully fall back to heuristic
    assert res["source"] == "heuristic"
