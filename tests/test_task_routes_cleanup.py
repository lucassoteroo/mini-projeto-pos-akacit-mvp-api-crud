from app.api import task_routes


class DummyRepo:
    last_instance = None

    def __init__(self):
        self.closed = False
        DummyRepo.last_instance = self

    def close(self):
        self.closed = True


def test_get_task_service_closes_repo(monkeypatch):
    # replace TaskRepository with DummyRepo to observe close() call
    monkeypatch.setattr(task_routes, "TaskRepository", DummyRepo)

    gen = task_routes.get_task_service()
    svc = next(gen)
    # ensure we got a service-like object
    assert svc is not None

    # closing the generator should trigger finally and call repo.close()
    gen.close()

    inst = DummyRepo.last_instance
    assert inst is not None
    assert inst.closed is True


def test_get_task_service_close_raises(monkeypatch):
    # simulate close() raising to cover exception handler
    class BadRepo:
        last_instance = None

        def __init__(self):
            BadRepo.last_instance = self

        def close(self):
            raise RuntimeError("fail-close")

    monkeypatch.setattr(task_routes, "TaskRepository", BadRepo)
    gen = task_routes.get_task_service()
    svc = next(gen)
    assert svc is not None
    # closing generator should swallow the exception
    gen.close()
    inst = BadRepo.last_instance
    assert inst is not None
