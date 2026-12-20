from pathlib import Path
import pytest
from astra.memory import MemoryStore
from astra.tasks import TaskManager
from astra.tools import ToolRegistry, ToolSpec
from astra.supervisor import Supervisor, Step, PlanError

def test_supervisor_executes_bounded_registered_steps(tmp_path: Path):
    manager = TaskManager(MemoryStore(tmp_path / "state.db"))
    task = manager.create("sum two values")
    registry = ToolRegistry()
    registry.register(ToolSpec("math.add", lambda a, b: a + b))
    supervisor = Supervisor(manager, registry)
    result = supervisor.execute(task, [Step("math.add", {"a": 2, "b": 3}, "add values")])
    assert result[0]["output"] == 5
    assert manager.latest_checkpoint(task).state == "step_completed"

def test_supervisor_rejects_empty_and_oversized_plans(tmp_path: Path):
    supervisor = Supervisor(TaskManager(MemoryStore(tmp_path / "state.db")),
                            ToolRegistry(), max_steps=1)
    with pytest.raises(PlanError):
        supervisor.validate_plan([])
    with pytest.raises(PlanError):
        supervisor.validate_plan([Step("x", {}, "one"), Step("x", {}, "two")])

def test_supervisor_failure_is_recorded(tmp_path: Path):
    manager = TaskManager(MemoryStore(tmp_path / "state.db"))
    task = manager.create("unknown tool")
    supervisor = Supervisor(manager, ToolRegistry())
    with pytest.raises(Exception):
        supervisor.execute(task, [Step("not.registered", {}, "must fail safely")])
    with manager.store._connect() as db:
        state = db.execute("SELECT state FROM tasks WHERE id=?", (task,)).fetchone()[0]
    assert state == "failed"
