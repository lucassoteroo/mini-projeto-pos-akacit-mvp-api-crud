import pytest

from app.repositories.task_repository import TaskRepository


@pytest.fixture
def repo():
    r = TaskRepository(db_path=":memory:")
    yield r
    try:
        r.close()
    except Exception:
        pass


def test_create_get_metadata(repo):
    meta = {"importance": 7, "tags": ["x", "y"]}
    t = repo.create(title="hello", metadata=meta)
    got = repo.get(t["id"])
    assert got is not None
    assert got["metadata"] == meta


def test_update_ignores_unknown_fields(repo):
    t = repo.create(title="orig")
    updated = repo.update(t["id"], {"unknown": "x", "title": "new"})
    assert updated is not None
    assert updated["title"] == "new"
    # unknown field should not be present
    assert "unknown" not in updated


def test_bulk_create_and_list(repo):
    items = [
        {"title": "a"},
        {"title": "b", "priority": "high"},
        {"title": "c", "status": "done"},
    ]
    created = repo.bulk_create(items)
    assert len(created) == 3
    l = repo.list(limit=10)
    # list returns created items (order by created_at desc)
    assert len(l) >= 3


def test_corrupt_metadata_returns_empty(repo):
    t = repo.create(title="x", metadata={"k": "v"})
    # inject corrupt metadata directly
    cur = repo._conn.cursor()
    cur.execute("UPDATE tasks SET metadata = ? WHERE id = ?", ("{bad json", t["id"]))
    repo._conn.commit()
    got = repo.get(t["id"])
    assert got is not None
    assert got["metadata"] == {}


def test_delete(repo):
    t = repo.create(title="to-delete")
    ok = repo.delete(t["id"])
    assert ok is True
    assert repo.get(t["id"]) is None


def test_create_with_unserializable_metadata(repo):
    # sets are not JSON serializable; serializer should return '{}'
    bad_meta = {"a": {1, 2}}
    t = repo.create(title="x", metadata=bad_meta)
    got = repo.get(t["id"])
    assert got is not None
    assert got["metadata"] == {}


def test_update_empty_returns_get(repo):
    t = repo.create(title="orig")
    out = repo.update(t["id"], {})
    assert out is not None
    assert out["id"] == t["id"]


def test_update_metadata_serialization(repo):
    t = repo.create(title="meta")
    updated = repo.update(t["id"], {"metadata": {"k": "v"}})
    assert updated is not None
    assert updated["metadata"]["k"] == "v"
