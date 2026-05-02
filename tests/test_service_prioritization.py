from app.repositories.task_repository import TaskRepository
from app.services.task_service import TaskService
from app.models.task import TaskCreate


class SuccessAdvisor:
    def suggest_priority(self, task, context=None):
        return {"suggested_priority": "high", "score": 0.9, "source": "dummy"}


class RaisingAdvisor:
    def suggest_priority(self, task, context=None):
        raise RuntimeError("fail")


def test_prioritize_persists_suggested_priority_on_advisor_success():
    repo = TaskRepository(db_path=":memory:")
    try:
        svc = TaskService(repository=repo, priority_advisor=SuccessAdvisor())
        created = svc.create_task(TaskCreate(title="t"))
        res = svc.prioritize_task(created.id)
        assert res["suggested_priority"] == "high"
        # ensure persisted
        got = repo.get(created.id)
        assert got["priority"] == "high"
    finally:
        repo.close()


def test_prioritize_uses_heuristic_and_persists_on_advisor_exception():
    repo = TaskRepository(db_path=":memory:")
    try:
        svc = TaskService(repository=repo, priority_advisor=RaisingAdvisor())
        created = svc.create_task(TaskCreate(title="t"))
        res = svc.prioritize_task(created.id)
        assert "suggested_priority" in res
        # persisted priority must equal suggested (if present)
        got = repo.get(created.id)
        assert got is not None
        # priority may be updated to suggested or remain same; if suggested present, it should match
        if res.get("suggested_priority"):
            assert got["priority"] == res["suggested_priority"]
    finally:
        repo.close()
