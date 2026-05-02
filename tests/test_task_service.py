import pytest
from datetime import datetime, timedelta

from app.models.task import TaskCreate, TaskUpdate
from app.repositories.task_repository import TaskRepository
from app.services.task_service import TaskService


class DummyAdvisor:
    def suggest_priority(self, task, context=None):
        return {"suggested_priority": "medium", "score": 0.5, "source": "dummy"}


@pytest.fixture
def repository():
    repo = TaskRepository(db_path=":memory:")
    yield repo
    repo.close()


@pytest.fixture
def service(repository):
    return TaskService(repository=repository, priority_advisor=DummyAdvisor())


def test_create_task(service):
    payload = TaskCreate(title="Write tests", description="Create unit tests for TaskService")
    out = service.create_task(payload)

    assert out.id is not None
    assert out.title == "Write tests"
    assert out.description == "Create unit tests for TaskService"


def test_list_tasks(service):
    # create multiple tasks
    for i in range(3):
        service.create_task(TaskCreate(title=f"Task {i}"))

    items = service.list_tasks()
    assert len(items) >= 3


def test_update_task(service):
    created = service.create_task(TaskCreate(title="Old title"))
    upd = TaskUpdate(title="New title")
    updated = service.update_task(created.id, upd)

    assert updated is not None
    assert updated.title == "New title"


def test_delete_task(service):
    created = service.create_task(TaskCreate(title="To be deleted"))
    deleted = service.delete_task(created.id)

    assert deleted is True
    assert service.get_task(created.id) is None


def test_nonexistent_id_behaviour(service):
    # get/update/delete for a missing id
    assert service.get_task(9999) is None
    assert service.update_task(9999, TaskUpdate(title="x")) is None
    assert service.delete_task(9999) is False

    # prioritize_task should raise for missing id
    with pytest.raises(ValueError):
        service.prioritize_task(9999)
