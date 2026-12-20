from pathlib import Path
import sys
import pytest
from astra.evolution import EvolutionError, RuntimeEvolution

def make_release(path: Path, value: str = "ok"):
    path.mkdir()
    (path / "runtime.txt").write_text(value, encoding="utf-8")
    return path

def test_stage_validate_activate_and_snapshot(tmp_path):
    manager = RuntimeEvolution(tmp_path / "managed")
    commands = [[sys.executable, "-c", "from pathlib import Path; assert Path('runtime.txt').is_file()"]]
    manager.stage(make_release(tmp_path / "s1", "v1"), "v1")
    assert manager.activate("v1", health_check=lambda p: (p / "runtime.txt").read_text() == "v1",
                            validation_commands=commands).activated
    manager.stage(make_release(tmp_path / "s2", "v2"), "v2")
    manager.activate("v2", health_check=lambda p: True, validation_commands=commands)
    assert manager.current_version() == "v2"
    assert (manager.snapshots / "v1" / "runtime.txt").read_text() == "v1"

def test_failed_health_check_restores_previous_release(tmp_path):
    manager = RuntimeEvolution(tmp_path / "managed")
    commands = [[sys.executable, "-c", "pass"]]
    manager.stage(make_release(tmp_path / "s1"), "one")
    manager.activate("one", health_check=lambda p: True, validation_commands=commands)
    manager.stage(make_release(tmp_path / "s2"), "two")
    with pytest.raises(EvolutionError, match="previous runtime restored"):
        manager.activate("two", health_check=lambda p: False, validation_commands=commands)
    assert manager.current_version() == "one"

def test_failed_validation_never_activates(tmp_path):
    manager = RuntimeEvolution(tmp_path / "managed")
    manager.stage(make_release(tmp_path / "src"), "bad")
    with pytest.raises(EvolutionError, match="validation command"):
        manager.activate("bad", health_check=lambda p: True,
                         validation_commands=[[sys.executable, "-c", "raise SystemExit(7)"]])
    assert manager.current_version() is None

def test_rejects_path_like_version(tmp_path):
    manager = RuntimeEvolution(tmp_path / "managed")
    with pytest.raises(EvolutionError, match="safe identifier"):
        manager.stage(make_release(tmp_path / "src"), "../escape")
