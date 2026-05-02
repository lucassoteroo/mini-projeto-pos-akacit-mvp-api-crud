from app.repositories.task_repository import TaskRepository
from app.services.task_service import TaskService


class RaisingAdvisor:
    def suggest_priority(self, task, context=None):
        raise RuntimeError("advisor-fail")


def test_prioritize_last_resort_fallback(monkeypatch):
    repo = TaskRepository(db_path=":memory:")
    try:
        svc = TaskService(repository=repo, priority_advisor=RaisingAdvisor())
        created = svc.create_task(__import__("app").models.task.TaskCreate(title="t"))

        # make the heuristic helper raise to force last-resort fallback
        import app.services.priority_advisor as pa

        def bad_score(_):
            raise RuntimeError("bad")

        monkeypatch.setattr(pa, "_heuristic_score", bad_score)

        res = svc.prioritize_task(created.id)
        assert res["source"] == "fallback"
    finally:
        repo.close()


def test_prioritize_persist_exception(monkeypatch):
    # ensure that if repository.update raises during persist we don't crash
    class RepoBad(TaskRepository):
        def update(self, task_id, updates):
            raise RuntimeError("db write fail")

    repo = RepoBad(db_path=":memory:")
    try:
        svc = TaskService(repository=repo, priority_advisor=type("A", (), {"suggest_priority": lambda self, task, context=None: {"suggested_priority": "high", "score": 0.9, "source": "dummy"}})())
        created = svc.create_task(__import__("app").models.task.TaskCreate(title="t"))
        res = svc.prioritize_task(created.id)
        assert res["suggested_priority"] == "high"
        # repo.get should still exist and priority may be unchanged due to failure
        got = repo.get(created.id)
        assert got is not None
    finally:
        repo.close()
