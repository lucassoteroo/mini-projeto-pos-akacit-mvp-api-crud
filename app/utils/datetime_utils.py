from __future__ import annotations

from datetime import datetime, timezone
from typing import Optional


def dt_to_iso(dt: Optional[datetime]) -> Optional[str]:
    """Convert a datetime to an ISO-8601 string with trailing Z, or return None.

    Ensures the datetime is timezone-aware (UTC) before formatting.
    """
    if dt is None:
        return None
    return dt.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def now_iso() -> str:
    """Return current UTC time as ISO-8601 string with trailing Z."""
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
