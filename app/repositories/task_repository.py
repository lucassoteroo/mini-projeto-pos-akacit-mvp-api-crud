from __future__ import annotations

import json
import sqlite3
from datetime import datetime
from app.utils.datetime_utils import now_iso
from typing import Any, Dict, Iterable, List, Optional


def _serialize_metadata(metadata: Optional[Dict[str, Any]]) -> str:
    try:
        return json.dumps(metadata or {})
    except Exception:
        return "{}"


def _deserialize_metadata(text: Optional[str]) -> Dict[str, Any]:
    try:
        return json.loads(text or "{}")
    except Exception:
        return {}


class TaskRepository:
    """Lightweight SQLite-based repository for tasks (no external deps).

    Stores metadata as JSON and dates as ISO-8601 strings. Methods return
    plain dictionaries suitable for mapping to Pydantic models in the service layer.
    """

    def __init__(self, db_path: str = "./data/tasks.db") -> None:
        self._db_path = db_path
        self._conn = sqlite3.connect(self._db_path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._ensure_table()

    def _ensure_table(self) -> None:
        cur = self._conn.cursor()
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                due_date TEXT,
                priority TEXT,
                status TEXT DEFAULT 'todo',
                metadata TEXT DEFAULT '{}',
                created_at TEXT NOT NULL,
                updated_at TEXT
            )
            """
        )
        self._conn.commit()

    def close(self) -> None:
        self._conn.close()

    def _row_to_dict(self, row: sqlite3.Row) -> Dict[str, Any]:
        d = dict(row)
        # parse metadata JSON
        d["metadata"] = _deserialize_metadata(d.get("metadata"))
        return d

    def create(self, *, title: str, description: Optional[str] = None, due_date: Optional[str] = None,
               priority: Optional[str] = None, metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        now = now_iso()
        meta_text = _serialize_metadata(metadata)
        cur = self._conn.cursor()
        cur.execute(
            """
            INSERT INTO tasks (title, description, due_date, priority, metadata, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (title, description, due_date, priority, meta_text, now),
        )
        self._conn.commit()
        task_id = cur.lastrowid
        return self.get(task_id)  # type: ignore[return-value]

    def get(self, task_id: int) -> Optional[Dict[str, Any]]:
        cur = self._conn.cursor()
        cur.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
        row = cur.fetchone()
        if row is None:
            return None
        return self._row_to_dict(row)

    def list(self, limit: int = 100, offset: int = 0, *, status: Optional[str] = None,
             priority: Optional[str] = None) -> List[Dict[str, Any]]:
        q = "SELECT * FROM tasks"
        params: List[Any] = []
        clauses: List[str] = []
        if status:
            clauses.append("status = ?")
            params.append(status)
        if priority:
            clauses.append("priority = ?")
            params.append(priority)
        if clauses:
            q += " WHERE " + " AND ".join(clauses)
        q += " ORDER BY created_at DESC LIMIT ? OFFSET ?"
        params.extend([limit, offset])
        cur = self._conn.cursor()
        cur.execute(q, tuple(params))
        rows = cur.fetchall()
        return [self._row_to_dict(r) for r in rows]

    def update(self, task_id: int, updates: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        if not updates:
            return self.get(task_id)
        allowed = {"title", "description", "due_date", "priority", "status", "metadata"}
        sets: List[str] = []
        params: List[Any] = []
        for k, v in updates.items():
            if k not in allowed:
                continue
            if k == "metadata":
                v = json.dumps(v or {})
            sets.append(f"{k} = ?")
            params.append(v)
        params.append(now_iso())
        sets.append("updated_at = ?")
        params.append(task_id)
        q = f"UPDATE tasks SET {', '.join(sets)} WHERE id = ?"
        cur = self._conn.cursor()
        cur.execute(q, tuple(params))
        self._conn.commit()
        return self.get(task_id)

    def delete(self, task_id: int) -> bool:
        cur = self._conn.cursor()
        cur.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        self._conn.commit()
        return cur.rowcount > 0

    def bulk_create(self, items: Iterable[Dict[str, Any]]) -> List[Dict[str, Any]]:
        created = []
        for it in items:
            created.append(self.create(
                title=it.get("title", ""),
                description=it.get("description"),
                due_date=it.get("due_date"),
                priority=it.get("priority"),
                metadata=it.get("metadata"),
            ))
        return created
