from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict, Iterable, List, Optional
import logging

from app.models.task import TaskCreate, TaskOut, TaskUpdate
from app.services.priority_advisor import PriorityAdvisor as PriorityAdvisorImpl
from app.utils.datetime_utils import dt_to_iso



@dataclass
class TaskService:
    """Serviço de domínio para operações em tasks.

    Separa regras de negócio da camada de API. Recebe instâncias de `repository`
    e `priority_advisor` por injeção de dependência.
    """

    repository: Any
    priority_advisor: PriorityAdvisorImpl

    def create_task(self, payload: TaskCreate) -> TaskOut:
        """Cria uma tarefa e retorna a representação de saída."""
        record = self.repository.create(
            title=payload.title,
            description=payload.description,
            due_date=dt_to_iso(payload.due_date),
            priority=payload.priority,
            metadata=payload.metadata,
        )
        return TaskOut.model_validate(record)

    def list_tasks(self, limit: int = 100, offset: int = 0, *, status: Optional[str] = None,
                   priority: Optional[str] = None) -> List[TaskOut]:
        """Lista tarefas com paginação e filtros simples."""
        rows = self.repository.list(limit=limit, offset=offset, status=status, priority=priority)
        return [self._to_task_out(r) for r in rows]

    def get_task(self, task_id: int) -> Optional[TaskOut]:
        """Recupera uma tarefa por id."""
        row = self.repository.get(task_id)
        return self._to_task_out(row)

    def update_task(self, task_id: int, payload: TaskUpdate) -> Optional[TaskOut]:
        """Atualiza campos permitidos de uma tarefa."""
        updates: Dict[str, Any] = {}
        for k, v in payload.model_dump().items():
            if v is None:
                continue
            if k == "due_date":
                updates[k] = _dt_to_iso(v)
            else:
                updates[k] = v
        row = self.repository.update(task_id, updates)
        return self._to_task_out(row)

    def delete_task(self, task_id: int) -> bool:
        """Remove a tarefa; retorna True se removida."""
        return self.repository.delete(task_id)

    def prioritize_task(self, task_id: int, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Solicita sugestão de prioridade ao `priority_advisor` e persiste o resultado.

        Retorna o objeto de sugestão (ex.: {'suggested_priority': 'high', 'score': 0.92}).
        """
        task = self.repository.get(task_id)
        if task is None:
            raise ValueError("task not found")
        logger = logging.getLogger(__name__)

        try:
            suggestion = self.priority_advisor.suggest_priority(task=task, context=context)
        except Exception as exc:  # defensive: ensure we always fall back
            logger.exception("priority_advisor failed, using heuristic fallback: %s", exc)
            # compute heuristic fallback using module helpers
            try:
                from app.services import priority_advisor as pa

                sc = pa._heuristic_score(task)
                sp = pa._score_to_priority(sc)
                suggestion = {"suggested_priority": sp, "score": round(sc, 3), "source": "heuristic-fallback"}
            except Exception:
                # last-resort fallback
                suggestion = {"suggested_priority": "medium", "score": 0.5, "source": "fallback"}

        # Persistir a prioridade sugerida (se presente)
        suggested_priority = suggestion.get("suggested_priority")
        if suggested_priority:
            try:
                self.repository.update(task_id, {"priority": suggested_priority})
                logger.info("Persisted priority '%s' for task %s (source=%s)", suggested_priority, task_id, suggestion.get("source"))
            except Exception:
                logger.exception("Failed to persist suggested priority for task %s", task_id)

        return suggestion

    def _to_task_out(self, row: Optional[Dict[str, Any]]) -> Optional[TaskOut]:
        """Helper to convert repository row to `TaskOut` or return None."""
        if row is None:
            return None
        return TaskOut.model_validate(row)
