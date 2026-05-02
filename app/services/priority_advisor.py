from __future__ import annotations

"""Priority advisor: lightweight heuristic + optional LLM fallback.

Provides `PriorityAdvisor` which prefers a local heuristic and, when
configured via `OPENAI_API_KEY`, will attempt a short LLM call. Any
failure or missing dependency falls back to the heuristic result.
"""

import json
import logging
import os
import re
from datetime import datetime, timezone, timedelta
from typing import Any, Dict, Optional

try:
    import httpx
except Exception:  # pragma: no cover - optional dependency
    httpx = None

logger = logging.getLogger(__name__)


def _parse_iso(dt: Optional[str]) -> Optional[datetime]:
    if not dt:
        return None
    try:
        # Accept trailing Z or no-Z and return timezone-aware UTC datetime
        s = dt
        if s.endswith("Z"):
            s = s[:-1]
        dtobj = datetime.fromisoformat(s)
        if dtobj.tzinfo is None:
            return dtobj.replace(tzinfo=timezone.utc)
        return dtobj.astimezone(timezone.utc)
    except Exception:
        return None


def _heuristic_score(task: Dict[str, Any]) -> float:
    """Compute a lightweight priority score in [0,1] based on simple signals."""
    score = 0.5

    # respect an existing priority bias
    p = (task.get("priority") or "").lower()
    if p == "high":
        score += 0.15
    elif p == "low":
        score -= 0.15

    # near due date increases score
    due = _parse_iso(task.get("due_date") if isinstance(task.get("due_date"), str) else None)
    if due:
        now = datetime.now(timezone.utc)
        delta = due - now
        if delta <= timedelta(hours=24):
            score += 0.3
        elif delta <= timedelta(days=7):
            score += 0.12

    # metadata importance override
    meta = task.get("metadata") or {}
    try:
        importance = float(meta.get("importance", 0))
        score += max(min(importance / 10.0, 0.2), -0.2)
    except Exception:
        pass

    # description length as weak signal
    desc = task.get("description") or ""
    if len(desc) > 500:
        score += 0.05

    # clamp
    score = max(0.0, min(1.0, score))
    return score


def _score_to_priority(score: float) -> str:
    if score >= 0.75:
        return "high"
    if score >= 0.4:
        return "medium"
    return "low"


class PriorityAdvisor:
    """Priority advisor that uses a local heuristic and optionally calls an LLM.

    Behavior:
    - If `OPENAI_API_KEY` is not set, returns the local heuristic suggestion.
    - If set, attempts a call to OpenAI Chat Completions with a short timeout.
    - Any error or timeout falls back to the heuristic result (fail-safe).
    """

    def __init__(
        self,
        *,
        openai_api_key: Optional[str] = None,
        timeout: float = 3.0,
        model: Optional[str] = None,
    ) -> None:
        self.openai_api_key = openai_api_key or os.environ.get("OPENAI_API_KEY")
        self.timeout = timeout
        self.model = model or os.environ.get("OPENAI_MODEL") or "gpt-3.5-turbo"

    def suggest_priority(self, *, task: Dict[str, Any], context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Return suggestion dict: {suggested_priority, score, source}.

        This method never raises for normal errors; it falls back to heuristic.
        """
        heuristic_score = _heuristic_score(task)
        heuristic_priority = _score_to_priority(heuristic_score)
        base = {"suggested_priority": heuristic_priority, "score": round(heuristic_score, 3), "source": "heuristic"}

        if not self.openai_api_key:
            return base

        if httpx is None:
            logger.warning("httpx not available; skipping LLM call")
            return base

        # Try LLM call with timeout and safe parsing
        try:
            payload = {
                "model": self.model,
                "messages": [
                    {
                        "role": "system",
                        "content": (
                            "You are a priority advisor. Given a task JSON, return a JSON object with keys: "
                            "suggested_priority (one of low, medium, high), score (0.0-1.0). Respond with JSON only."
                        ),
                    },
                    {"role": "user", "content": json.dumps({"task": task, "context": context or {}})},
                ],
                "max_tokens": 120,
                "temperature": 0.0,
            }
            headers = {"Authorization": f"Bearer {self.openai_api_key}", "Content-Type": "application/json"}
            with httpx.Client(timeout=self.timeout) as client:
                resp = client.post("https://api.openai.com/v1/chat/completions", headers=headers, json=payload)
            if resp.status_code != 200:
                logger.warning("LLM call failed with status %s", resp.status_code)
                return base
            data = resp.json()
            # extract content string
            choices = data.get("choices") or []
            if not choices:
                return base
            content = choices[0].get("message", {}).get("content", "")

            # Attempt to extract JSON object from the content robustly
            suggestion = None
            try:
                suggestion = json.loads(content)
            except Exception:
                # try to find the first {...} block
                m = re.search(r"\{.*\}", content, re.DOTALL)
                if m:
                    try:
                        suggestion = json.loads(m.group(0))
                    except Exception:
                        suggestion = None

            if not suggestion:
                logger.warning("LLM returned unparsable content, falling back to heuristic")
                return base

            sp = suggestion.get("suggested_priority") or suggestion.get("priority")
            sc = suggestion.get("score")
            try:
                sc = float(sc)
            except Exception:
                sc = None
            if sp and sc is not None:
                sp = sp.lower()
                sc = max(0.0, min(1.0, sc))
                return {"suggested_priority": sp, "score": round(sc, 3), "source": "llm"}
            return base
        except Exception as exc:  # pragma: no cover - defensive
            logger.exception("LLM prioritization failed, falling back to heuristic: %s", exc)
            return base
