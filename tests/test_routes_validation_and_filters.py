import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.api.task_routes import get_task_service, router
from app.repositories.task_repository import TaskRepository
from app.services.task_service import TaskService


class DummyAdvisor:
    def suggest_priority(self, task, context=None):
        return {"suggested_priority": "medium", "score": 0.5, "source": "dummy"}


@pytest.fixture
def client():
    app.include_router(router)
    repo = TaskRepository(db_path=":memory:")

    def _override_get_task_service():
        svc = TaskService(repository=repo, priority_advisor=DummyAdvisor())
        yield svc

    app.dependency_overrides[get_task_service] = _override_get_task_service
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.pop(get_task_service, None)
    try:
        repo.close()
    except Exception:
        pass


def test_create_returns_422_on_empty_title(client):
    resp = client.post("/tasks", json={"title": ""})
    assert resp.status_code == 422


def test_list_filters_by_priority_and_status(client):
    # create tasks with different priorities and statuses
    r1 = client.post("/tasks", json={"title": "A", "priority": "high"})
    assert r1.status_code == 201
    id1 = r1.json()["id"]

    r2 = client.post("/tasks", json={"title": "B", "priority": "low"})
    assert r2.status_code == 201
    id2 = r2.json()["id"]

    # set task 2 to done
    r = client.put(f"/tasks/{id2}", json={"status": "done"})
    assert r.status_code == 200

    # filter priority=high
    r = client.get("/tasks?priority=high")
    assert r.status_code == 200
    assert all(t["priority"] == "high" for t in r.json())

    # filter status=done
    r = client.get("/tasks?status=done")
    assert r.status_code == 200
    assert all(t["status"] == "done" for t in r.json())
