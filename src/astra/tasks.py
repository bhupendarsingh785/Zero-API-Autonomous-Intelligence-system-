"""Durable task lifecycle and resumable checkpoints."""
from dataclasses import dataclass
from datetime import datetime, timezone
from enum import Enum
import json
from .memory import MemoryStore

class TaskState(str, Enum):
    CREATED = "created"
    PLANNING = "planning"
    READY = "ready"
    RUNNING = "running"
    VERIFYING = "verifying"
    COMPLETED = "completed"
    FAILED = "failed"
    PAUSED = "paused"

_ALLOWED = {
    TaskState.CREATED: {TaskState.PLANNING, TaskState.FAILED},
    TaskState.PLANNING: {TaskState.READY, TaskState.FAILED, TaskState.PAUSED},
    TaskState.READY: {TaskState.RUNNING, TaskState.FAILED, TaskState.PAUSED},
    TaskState.RUNNING: {TaskState.VERIFYING, TaskState.FAILED, TaskState.PAUSED},
    TaskState.VERIFYING: {TaskState.COMPLETED, TaskState.RUNNING, TaskState.FAILED, TaskState.PAUSED},
    TaskState.PAUSED: {TaskState.PLANNING, TaskState.READY, TaskState.RUNNING, TaskState.FAILED},
    TaskState.FAILED: set(),
    TaskState.COMPLETED: set(),
}

@dataclass(frozen=True)
class Checkpoint:
    task_id: int
    step: int
    state: str
    payload: dict

class TaskManager:
    def __init__(self, store: MemoryStore):
        self.store = store
        with self.store._connect() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS checkpoints (
                task_id INTEGER NOT NULL, step INTEGER NOT NULL,
                state TEXT NOT NULL, payload TEXT NOT NULL,
                created_at TEXT NOT NULL,
                PRIMARY KEY(task_id, step)
            )""")

    def create(self, goal: str) -> int:
        if not goal.strip():
            raise ValueError("goal must not be empty")
        task_id = self.store.create_task(goal.strip())
        self.store.audit(task_id, "task.created", {"goal": goal.strip()})
        return task_id

    def transition(self, task_id: int, target: TaskState):
        with self.store._connect() as db:
            row = db.execute("SELECT state FROM tasks WHERE id=?", (task_id,)).fetchone()
            if row is None:
                raise KeyError(f"unknown task: {task_id}")
            current = TaskState(row[0])
            if target not in _ALLOWED[current]:
                raise ValueError(f"invalid task transition: {current.value} -> {target.value}")
            now = datetime.now(timezone.utc).isoformat()
            db.execute("UPDATE tasks SET state=?, updated_at=? WHERE id=?",
                       (target.value, now, task_id))
        self.store.audit(task_id, "task.transition", {"from": current.value, "to": target.value})

    def checkpoint(self, task_id: int, step: int, state: str, payload: dict):
        if step < 0:
            raise ValueError("step must be non-negative")
        encoded = json.dumps(payload, ensure_ascii=False)
        with self.store._connect() as db:
            exists = db.execute("SELECT 1 FROM tasks WHERE id=?", (task_id,)).fetchone()
            if exists is None:
                raise KeyError(f"unknown task: {task_id}")
            db.execute("""INSERT INTO checkpoints(task_id,step,state,payload,created_at)
                VALUES(?,?,?,?,?) ON CONFLICT(task_id,step) DO UPDATE SET
                state=excluded.state,payload=excluded.payload,created_at=excluded.created_at""",
                (task_id, step, state, encoded, datetime.now(timezone.utc).isoformat()))
        self.store.audit(task_id, "task.checkpoint", {"step": step, "state": state})

    def latest_checkpoint(self, task_id: int) -> Checkpoint | None:
        with self.store._connect() as db:
            row = db.execute("""SELECT step,state,payload FROM checkpoints
                WHERE task_id=? ORDER BY step DESC LIMIT 1""", (task_id,)).fetchone()
        if row is None:
            return None
        return Checkpoint(task_id, int(row[0]), row[1], json.loads(row[2]))
