from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, Literal, Optional

from pydantic import BaseModel, Field, ConfigDict


PRIORITY = Literal["low", "medium", "high"]
STATUS = Literal["todo", "in_progress", "done"]


class TaskCreate(BaseModel):
    """Payload para criação de uma nova tarefa."""

    title: str = Field(..., min_length=1, max_length=200, description="Título curto da tarefa")
    description: Optional[str] = Field(None, max_length=2000, description="Descrição detalhada")
    due_date: Optional[datetime] = Field(None, description="Data/hora de vencimento em UTC")
    priority: PRIORITY = Field("medium", description="Prioridade: low|medium|high")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Dados livres associados à tarefa")

    model_config = ConfigDict(extra="forbid")


class TaskUpdate(BaseModel):
    """Campos opcionais para atualização parcial de uma tarefa."""

    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    due_date: Optional[datetime] = None
    priority: Optional[PRIORITY] = None
    status: Optional[STATUS] = None
    metadata: Optional[Dict[str, Any]] = None

    model_config = ConfigDict(extra="forbid")


class TaskOut(BaseModel):
    """Representação retornada pela API para uma tarefa."""

    id: int
    title: str
    description: Optional[str]
    due_date: Optional[datetime]
    priority: PRIORITY
    status: STATUS
    metadata: Dict[str, Any]
    created_at: datetime
    updated_at: Optional[datetime]

    # allow constructing from ORM objects with attributes
    model_config = ConfigDict(from_attributes=True)
