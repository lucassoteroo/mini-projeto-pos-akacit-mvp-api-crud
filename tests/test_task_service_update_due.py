from datetime import datetime, timezone

from app.repositories.task_repository import TaskRepository
from app.services.task_service import TaskService
from app.models.task import TaskCreate, TaskUpdate


def test_update_due_date_converted_and_persisted():
    repo = TaskRepository(db_path=":memory:")
    try:
        svc = TaskService(repository=repo, priority_advisor=None)
        created = svc.create_task(TaskCreate(title="t", due_date=None))
        # update with a datetime
        dt = datetime.now(timezone.utc)
        upd = svc.update_task(created.id, TaskUpdate(due_date=dt))
        assert upd is not None
        got = repo.get(created.id)
        assert got["due_date"] is not None
    finally:
        repo.close()
