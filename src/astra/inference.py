"""Subprocess-only local model adapter. No HTTP endpoints are supported."""
from pathlib import Path
import subprocess

class InferenceError(RuntimeError):
    pass

class LocalCLIModel:
    def __init__(self, executable: str, model_path: Path | None, timeout: int = 120):
        self.executable = executable
        self.model_path = model_path
        self.timeout = timeout

    def available(self) -> bool:
        import shutil
        return shutil.which(self.executable) is not None

    def generate(self, prompt: str, max_tokens: int = 256) -> str:
        if not self.model_path or not self.model_path.is_file():
            raise InferenceError("Set ASTRA_MODEL_PATH to an existing local GGUF model file.")
        if not self.available():
            raise InferenceError(f"Local CLI executable not found: {self.executable}")
        if not 1 <= max_tokens <= 4096:
            raise ValueError("max_tokens must be between 1 and 4096")
        command = [
            self.executable, "-m", str(self.model_path), "-p", prompt,
            "-n", str(max_tokens), "--single-turn",
        ]
        try:
            result = subprocess.run(command, capture_output=True, text=True,
                                    timeout=self.timeout, check=False)
        except subprocess.TimeoutExpired as exc:
            raise InferenceError("Local model inference timed out.") from exc
        if result.returncode:
            raise InferenceError(result.stderr.strip() or "Local model CLI failed.")
        return result.stdout.strip()
