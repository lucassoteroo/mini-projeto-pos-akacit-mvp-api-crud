import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.api.task_routes import router, get_task_service
from app.repositories.task_repository import TaskRepository
from app.services.task_service import TaskService


class DummyAdvisor:
    def suggest_priority(self, task, context=None):
        return {"suggested_priority": "medium", "score": 0.5, "source": "dummy"}


@pytest.fixture
def client():
    # include router into the test app
    app.include_router(router)

    # create a single in-memory repository for the test client lifetime
    repo = TaskRepository(db_path=":memory:")

    # override dependency to return a service that shares the same repo
    def _override_get_task_service():
        svc = TaskService(repository=repo, priority_advisor=DummyAdvisor())
        yield svc

    app.dependency_overrides[get_task_service] = _override_get_task_service

    with TestClient(app) as c:
        yield c
    # cleanup override and close repo for other tests
    app.dependency_overrides.pop(get_task_service, None)
    try:
        repo.close()
    except Exception:
        pass


def test_routes_create_get_update_delete(client):
    # create
    resp = client.post("/tasks", json={"title": "New Task"})
    assert resp.status_code == 201
    data = resp.json()
    task_id = data["id"]
    assert resp.headers.get("Location") == f"/tasks/{task_id}"

    # get
    resp = client.get(f"/tasks/{task_id}")
    assert resp.status_code == 200
    assert resp.json()["title"] == "New Task"

    # list
    resp = client.get("/tasks")
    assert resp.status_code == 200
    assert any(t["id"] == task_id for t in resp.json())

    # update
    resp = client.put(f"/tasks/{task_id}", json={"title": "Updated"})
    assert resp.status_code == 200
    assert resp.json()["title"] == "Updated"

    # delete
    resp = client.delete(f"/tasks/{task_id}")
    assert resp.status_code == 204

    # get missing
    resp = client.get(f"/tasks/{task_id}")
    assert resp.status_code == 404


def test_404_on_missing_delete_and_update(client):
    # delete missing
    resp = client.delete("/tasks/9999")
    assert resp.status_code == 404

    # update missing
    resp = client.put("/tasks/9999", json={"title": "x"})
    assert resp.status_code == 404
