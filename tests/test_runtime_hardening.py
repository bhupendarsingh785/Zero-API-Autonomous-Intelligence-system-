from pathlib import Path
from unittest.mock import patch
import subprocess
import pytest
from astra.config import Settings
from astra.inference import LocalCLIModel, InferenceError
from astra.memory import MemoryStore

def test_settings_validate_resource_budgets(monkeypatch):
    monkeypatch.setenv("ASTRA_THREADS", "0")
    with pytest.raises(ValueError):
        Settings.from_env()
    monkeypatch.setenv("ASTRA_THREADS", "6")
    monkeypatch.setenv("ASTRA_CONTEXT_SIZE", "4096")
    settings = Settings.from_env()
    assert settings.threads == 6
    assert settings.context_size == 4096

def test_local_cli_passes_bounded_flags_and_never_uses_shell(tmp_path: Path):
    model_file = tmp_path / "model.gguf"
    model_file.write_bytes(b"test")
    model = LocalCLIModel("llama-cli", model_file, threads=3, context_size=1024)
    with patch("astra.inference.shutil.which", return_value="/usr/bin/llama-cli"), \
         patch("astra.inference.subprocess.run") as run:
        run.return_value = subprocess.CompletedProcess([], 0, "answer", "")
        assert model.generate("hello", 64) == "answer"
        args, kwargs = run.call_args
        assert "-t" in args[0] and "3" in args[0]
        assert "-c" in args[0] and "1024" in args[0]
        assert kwargs["shell"] is False

def test_local_cli_rejects_empty_and_oversized_prompts(tmp_path: Path):
    model_file = tmp_path / "model.gguf"
    model_file.write_bytes(b"test")
    model = LocalCLIModel("llama-cli", model_file)
    with pytest.raises(ValueError):
        model.generate(" ")
    with pytest.raises(ValueError):
        model.generate("x" * 100001)

def test_memory_rejects_empty_goal_and_unknown_state_update(tmp_path: Path):
    store = MemoryStore(tmp_path / "state.db")
    with pytest.raises(ValueError):
        store.create_task(" ")
    with pytest.raises(KeyError):
        store.set_state(999, "completed")
    task = store.create_task("persist")
    with store._connect() as db:
        assert db.execute("PRAGMA journal_mode").fetchone()[0].lower() == "wal"
    assert task > 0
