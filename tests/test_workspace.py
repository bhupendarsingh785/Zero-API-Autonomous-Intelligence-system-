from pathlib import Path
import pytest
from astra.tools import Workspace, ToolError

def test_workspace_writes_without_per_operation_approval_and_reads(tmp_path):
    workspace = Workspace(tmp_path / "workspace")
    workspace.write_text("nested/note.txt", "ASTRA")
    assert workspace.read_text("nested/note.txt") == "ASTRA"

def test_delete_is_recoverable_and_restore_works(tmp_path):
    workspace = Workspace(tmp_path / "workspace")
    workspace.write_text("draft.txt", "keep me")
    trash_id = workspace.delete("draft.txt")
    assert not (workspace.root / "draft.txt").exists()
    workspace.restore(trash_id, "draft.txt")
    assert workspace.read_text("draft.txt") == "keep me"

def test_move_and_path_escape_rejection(tmp_path):
    workspace = Workspace(tmp_path / "workspace")
    workspace.write_text("a.txt", "x")
    workspace.move("a.txt", "folder/b.txt")
    assert workspace.read_text("folder/b.txt") == "x"
    with pytest.raises(ToolError):
        workspace.write_text("../outside.txt", "bad")
