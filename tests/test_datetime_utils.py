from datetime import datetime, timezone

from app.utils import datetime_utils as du


def test_dt_to_iso_none():
    assert du.dt_to_iso(None) is None


def test_dt_to_iso_naive_and_tzaware():
    now = datetime.now(timezone.utc)
    # pass a naive datetime as well to ensure dt_to_iso handles tz-aware conversion
    naive = now.replace(tzinfo=None)
    s = du.dt_to_iso(naive)
    assert s.endswith("Z")

    aware = datetime.now(timezone.utc)
    s2 = du.dt_to_iso(aware)
    assert s2.endswith("Z")


def test_now_iso_format():
    s = du.now_iso()
    assert s.endswith("Z")
    # basic parseability
    dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
    assert dt.tzinfo is not None
