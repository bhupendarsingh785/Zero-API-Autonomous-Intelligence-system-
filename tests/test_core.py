from pathlib import Path
import pytest
from astra.memory import MemoryStore
from astra.policy import Policy
from astra.inference import LocalCLIModel, InferenceError

def test_task_persistence_and_audit(tmp_path: Path):
    store = MemoryStore(tmp_path / "state.sqlite3")
    task_id = store.create_task("check a local project")
    store.set_state(task_id, "completed", "verified")
    store.audit(task_id, "task.completed", {"checks": 3})
    with store._connect() as db:
        row = db.execute("SELECT state,result FROM tasks WHERE id=?", (task_id,)).fetchone()
        event = db.execute("SELECT event FROM audit WHERE task_id=?", (task_id,)).fetchone()
    assert row == ("completed", "verified")
    assert event == ("task.completed",)

def test_policy_requires_approval_for_unknown_tool():
    policy = Policy()
    assert policy.check("memory.read").allowed
    assert not policy.check("shell.exec").allowed
    assert policy.check("shell.exec", approved=True).allowed

def test_model_refuses_missing_model():
    model = LocalCLIModel("missing-llama-cli", None)
    with pytest.raises(InferenceError):
        model.generate("hello")
