"""Runtime configuration with explicit local-only defaults."""
from dataclasses import dataclass
import os
from pathlib import Path

@dataclass(frozen=True)
class Settings:
    model_path: Path | None
    llama_cli: str
    database_path: Path
    offline_locked: bool = True

    @classmethod
    def from_env(cls) -> "Settings":
        model = os.getenv("ASTRA_MODEL_PATH")
        return cls(
            model_path=Path(model).expanduser() if model else None,
            llama_cli=os.getenv("ASTRA_LLAMA_CLI", "llama-cli"),
            database_path=Path(os.getenv("ASTRA_DB_PATH", ".astra/memory.sqlite3")),
            offline_locked=os.getenv("ASTRA_OFFLINE_LOCKED", "1").lower() not in {"0", "false", "no"},
        )
