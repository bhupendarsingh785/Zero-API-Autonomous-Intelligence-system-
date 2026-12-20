"""Runtime configuration with explicit local-only defaults."""
from dataclasses import dataclass
import os
from pathlib import Path

def _bounded_int(name: str, default: int, low: int, high: int) -> int:
    raw = os.getenv(name)
    if raw is None:
        return default
    try:
        value = int(raw)
    except ValueError as exc:
        raise ValueError(f"{name} must be an integer") from exc
    if not low <= value <= high:
        raise ValueError(f"{name} must be between {low} and {high}")
    return value

@dataclass(frozen=True)
class Settings:
    model_path: Path | None
    llama_cli: str
    database_path: Path
    offline_locked: bool = True
    threads: int = 4
    context_size: int = 2048
    inference_timeout: int = 180

    @classmethod
    def from_env(cls) -> "Settings":
        model = os.getenv("ASTRA_MODEL_PATH")
        return cls(
            model_path=Path(model).expanduser() if model else None,
            llama_cli=os.getenv("ASTRA_LLAMA_CLI", "llama-cli"),
            database_path=Path(os.getenv("ASTRA_DB_PATH", ".astra/memory.sqlite3")),
            offline_locked=os.getenv("ASTRA_OFFLINE_LOCKED", "1").lower() not in {"0", "false", "no"},
            threads=_bounded_int("ASTRA_THREADS", 4, 1, 256),
            context_size=_bounded_int("ASTRA_CONTEXT_SIZE", 2048, 256, 131072),
            inference_timeout=_bounded_int("ASTRA_INFERENCE_TIMEOUT", 180, 1, 3600),
        )
