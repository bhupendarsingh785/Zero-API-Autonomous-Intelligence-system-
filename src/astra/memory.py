"""SQLite task state and audit persistence."""
import json
import sqlite3
from pathlib import Path
from datetime import datetime, timezone

class MemoryStore:
    def __init__(self, path: Path):
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                goal TEXT NOT NULL, state TEXT NOT NULL,
                result TEXT, created_at TEXT NOT NULL, updated_at TEXT NOT NULL
            )""")
            db.execute("""CREATE TABLE IF NOT EXISTS audit (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_id INTEGER, event TEXT NOT NULL, details TEXT NOT NULL,
                created_at TEXT NOT NULL
            )""")

    def _connect(self):
        return sqlite3.connect(self.path)

    def create_task(self, goal: str) -> int:
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as db:
            cur = db.execute("INSERT INTO tasks(goal,state,created_at,updated_at) VALUES(?,?,?,?)",
                             (goal, "created", now, now))
            return int(cur.lastrowid)

    def set_state(self, task_id: int, state: str, result: str | None = None):
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as db:
            db.execute("UPDATE tasks SET state=?, result=?, updated_at=? WHERE id=?",
                       (state, result, now, task_id))

    def audit(self, task_id: int | None, event: str, details: dict):
        with self._connect() as db:
            db.execute("INSERT INTO audit(task_id,event,details,created_at) VALUES(?,?,?,?)",
                       (task_id, event, json.dumps(details, ensure_ascii=False),
                        datetime.now(timezone.utc).isoformat()))
