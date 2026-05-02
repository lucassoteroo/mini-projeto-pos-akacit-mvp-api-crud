from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Response, status

from app.models.task import TaskCreate, TaskOut, TaskUpdate
from app.repositories.task_repository import TaskRepository
from app.services.priority_advisor import PriorityAdvisor
from app.services.task_service import TaskService


router = APIRouter(prefix="/tasks", tags=["tasks"])


def get_task_service() -> TaskService:
    """Dependency that provides a TaskService and ensures repository cleanup."""
    repo = TaskRepository()
    advisor = PriorityAdvisor()
    svc = TaskService(repository=repo, priority_advisor=advisor)
    try:
        yield svc
    finally:
        try:
            repo.close()
        except Exception:
            pass


@router.post("", response_model=TaskOut, status_code=status.HTTP_201_CREATED)
def create_task(payload: TaskCreate, response: Response, service: TaskService = Depends(get_task_service)) -> TaskOut:
    task = service.create_task(payload)
    response.headers["Location"] = f"/tasks/{task.id}"
    return task


@router.get("", response_model=List[TaskOut])
def list_tasks(
    limit: int = 100,
    offset: int = 0,
    status: Optional[str] = None,
    priority: Optional[str] = None,
    service: TaskService = Depends(get_task_service),
) -> List[TaskOut]:
    return service.list_tasks(limit=limit, offset=offset, status=status, priority=priority)


@router.get("/{task_id}", response_model=TaskOut)
def get_task(task_id: int, service: TaskService = Depends(get_task_service)) -> TaskOut:
    task = service.get_task(task_id)
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="task not found")
    return task


@router.put("/{task_id}", response_model=TaskOut)
def update_task(task_id: int, payload: TaskUpdate, service: TaskService = Depends(get_task_service)) -> TaskOut:
    updated = service.update_task(task_id, payload)
    if updated is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="task not found")
    return updated


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int, service: TaskService = Depends(get_task_service)) -> Response:
    ok = service.delete_task(task_id)
    if not ok:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="task not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
