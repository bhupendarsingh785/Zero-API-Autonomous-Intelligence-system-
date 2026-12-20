"""SQLite task state and audit persistence."""
import json
import sqlite3
from pathlib import Path
from datetime import datetime, timezone

class MemoryStore:
    def __init__(self, path: Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as db:
            db.execute("PRAGMA journal_mode=WAL")
            db.execute("PRAGMA foreign_keys=ON")
            db.execute("""CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                goal TEXT NOT NULL, state TEXT NOT NULL,
                result TEXT, created_at TEXT NOT NULL, updated_at TEXT NOT NULL
            )""")
            db.execute("""CREATE TABLE IF NOT EXISTS audit (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_id INTEGER REFERENCES tasks(id), event TEXT NOT NULL,
                details TEXT NOT NULL, created_at TEXT NOT NULL
            )""")

    def _connect(self):
        db = sqlite3.connect(self.path, timeout=10)
        db.execute("PRAGMA busy_timeout=10000")
        db.execute("PRAGMA foreign_keys=ON")
        return db

    def create_task(self, goal: str) -> int:
        if not isinstance(goal, str) or not goal.strip():
            raise ValueError("goal must be a non-empty string")
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as db:
            cur = db.execute("INSERT INTO tasks(goal,state,created_at,updated_at) VALUES(?,?,?,?)",
                             (goal.strip(), "created", now, now))
            return int(cur.lastrowid)

    def set_state(self, task_id: int, state: str, result: str | None = None):
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as db:
            cur = db.execute("UPDATE tasks SET state=?, result=?, updated_at=? WHERE id=?",
                             (state, result, now, task_id))
            if cur.rowcount != 1:
                raise KeyError(f"unknown task: {task_id}")

    def audit(self, task_id: int | None, event: str, details: dict):
        if not isinstance(event, str) or not event.strip() or not isinstance(details, dict):
            raise ValueError("audit event and details are required")
        with self._connect() as db:
            db.execute("INSERT INTO audit(task_id,event,details,created_at) VALUES(?,?,?,?)",
                       (task_id, event, json.dumps(details, ensure_ascii=False),
                        datetime.now(timezone.utc).isoformat()))
