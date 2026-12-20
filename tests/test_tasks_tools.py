from pathlib import Path
import pytest
from astra.memory import MemoryStore
from astra.tasks import TaskManager, TaskState
from astra.tools import Workspace, ToolError, ToolRegistry, ToolSpec

def test_task_state_machine_and_checkpoint_resume(tmp_path: Path):
    manager = TaskManager(MemoryStore(tmp_path / "state.db"))
    task_id = manager.create("build a small feature")
    manager.transition(task_id, TaskState.PLANNING)
    manager.transition(task_id, TaskState.READY)
    manager.transition(task_id, TaskState.RUNNING)
    manager.checkpoint(task_id, 2, "running", {"completed": ["inspect"], "next": "implement"})
    checkpoint = manager.latest_checkpoint(task_id)
    assert checkpoint is not None
    assert checkpoint.step == 2
    assert checkpoint.payload["next"] == "implement"
    with pytest.raises(ValueError):
        manager.transition(task_id, TaskState.CREATED)

def test_workspace_blocks_traversal_and_allows_autonomous_writes(tmp_path: Path):
    workspace = Workspace(tmp_path / "work")
    with pytest.raises(ToolError):
        workspace.resolve("../outside.txt")
    workspace.write_text("a.txt", "autonomous")
    assert workspace.read_text("a.txt") == "autonomous"
    workspace.write_text("nested/a.txt", "safe")
    assert workspace.read_text("nested/a.txt") == "safe"

def test_registry_rejects_unknown_and_duplicate_tools():
    registry = ToolRegistry()
    registry.register(ToolSpec("memory.read", lambda key: key))
    assert registry.call("memory.read", {"key": "value"}) == "value"
    with pytest.raises(ToolError):
        registry.call("shell.exec", {"command": "echo unsafe"})
    with pytest.raises(ValueError):
        registry.register(ToolSpec("memory.read", lambda key: key))

def test_tool_schema_rejects_unknown_missing_and_wrong_type_arguments():
    registry = ToolRegistry()
    registry.register(ToolSpec(
        "math.add", lambda a, b: a + b,
        argument_schema={
            "type": "object",
            "required": ["a", "b"],
            "properties": {"a": {"type": "integer"}, "b": {"type": "integer"}},
            "additionalProperties": False,
        },
    ))
    assert registry.call("math.add", {"a": 2, "b": 3}) == 5
    for args in ({"a": 2}, {"a": "2", "b": 3}, {"a": 2, "b": 3, "unsafe": True}):
        with pytest.raises(ToolError):
            registry.call("math.add", args)

def test_approval_is_checked_before_handler_runs():
    calls = []
    registry = ToolRegistry()
    registry.register(ToolSpec("file.delete", lambda path: calls.append(path),
                               requires_approval=True))
    with pytest.raises(ToolError):
        registry.call("file.delete", {"path": "important.txt"})
    assert calls == []
    registry.call("file.delete", {"path": "important.txt"}, approved=True)
    assert calls == ["important.txt"]
