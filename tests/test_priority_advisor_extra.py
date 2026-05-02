import pytest

from app.services import priority_advisor as pa


def test_score_to_priority_boundaries():
    assert pa._score_to_priority(0.749) == "medium"
    assert pa._score_to_priority(0.75) == "high"
    assert pa._score_to_priority(0.399) == "low"
    assert pa._score_to_priority(0.4) == "medium"


def test_no_api_key_uses_heuristic():
    adv = pa.PriorityAdvisor(openai_api_key=None)
    out = adv.suggest_priority(task={})
    assert out["source"] == "heuristic"


def test_httpx_not_available(monkeypatch):
    monkeypatch.setattr(pa, "httpx", None)
    adv = pa.PriorityAdvisor(openai_api_key="key")
    out = adv.suggest_priority(task={})
    assert out["source"] == "heuristic"


class DummyResp:
    def __init__(self, status_code, data, content_text=None):
        self.status_code = status_code
        self._data = data
        self._text = content_text or ""

    def json(self):
        return self._data


class DummyClientOK:
    def __init__(self, response):
        self.response = response

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def post(self, *args, **kwargs):
        return self.response


def test_llm_success_json(monkeypatch):
    # LLM returns correct JSON content
    content = '{"suggested_priority":"High","score":0.9}'
    data = {"choices": [{"message": {"content": content}}]}
    resp = DummyResp(200, data)

    class X:
        Client = lambda self, timeout: DummyClientOK(resp)

    monkeypatch.setattr(pa, "httpx", X())
    adv = pa.PriorityAdvisor(openai_api_key="k")
    out = adv.suggest_priority(task={})
    assert out["source"] == "llm"
    assert out["suggested_priority"] == "high"
    assert abs(out["score"] - 0.9) < 1e-6


def test_llm_success_embedded_json(monkeypatch):
    # LLM returns a text containing a JSON block
    content = 'Some explanation:\n{"priority":"low","score":"0.2"}\nThanks.'
    data = {"choices": [{"message": {"content": content}}]}
    resp = DummyResp(200, data)

    class X:
        Client = lambda self, timeout: DummyClientOK(resp)

    monkeypatch.setattr(pa, "httpx", X())
    adv = pa.PriorityAdvisor(openai_api_key="k")
    out = adv.suggest_priority(task={})
    assert out["source"] == "llm"
    assert out["suggested_priority"] == "low"
    assert abs(out["score"] - 0.2) < 1e-6


def test_llm_non_200_falls_back(monkeypatch):
    resp = DummyResp(500, {})

    class X:
        Client = lambda self, timeout: DummyClientOK(resp)

    monkeypatch.setattr(pa, "httpx", X())
    adv = pa.PriorityAdvisor(openai_api_key="k")
    out = adv.suggest_priority(task={})
    assert out["source"] == "heuristic"


def test_llm_unparsable_content_falls_back(monkeypatch):
    data = {"choices": [{"message": {"content": "no json here"}}]}
    resp = DummyResp(200, data)

    class X:
        Client = lambda self, timeout: DummyClientOK(resp)

    monkeypatch.setattr(pa, "httpx", X())
    adv = pa.PriorityAdvisor(openai_api_key="k")
    out = adv.suggest_priority(task={})
    assert out["source"] == "heuristic"


def test_client_exception_falls_back(monkeypatch):
    class ClientErr:
        def __init__(self, timeout):
            pass

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc, tb):
            return False

        def post(self, *args, **kwargs):
            raise RuntimeError("boom")

    class X:
        Client = lambda self, timeout: ClientErr(timeout)

    monkeypatch.setattr(pa, "httpx", X())
    adv = pa.PriorityAdvisor(openai_api_key="k")
    out = adv.suggest_priority(task={})
    assert out["source"] == "heuristic"
