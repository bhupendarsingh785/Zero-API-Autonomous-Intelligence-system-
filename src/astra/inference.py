"""Subprocess-only local model adapter. Never invokes a shell or HTTP server."""
from pathlib import Path
import shutil
import subprocess

class InferenceError(RuntimeError):
    pass

class LocalCLIModel:
    def __init__(self, executable: str, model_path: Path | None, timeout: int = 180,
                 threads: int = 4, context_size: int = 2048):
        if timeout < 1 or threads < 1 or context_size < 256:
            raise ValueError("timeout, threads, and context_size must be positive and bounded")
        self.executable = executable
        self.model_path = model_path
        self.timeout = min(timeout, 3600)
        self.threads = min(threads, 256)
        self.context_size = min(context_size, 131072)

    def available(self) -> bool:
        return shutil.which(self.executable) is not None

    def generate(self, prompt: str, max_tokens: int = 256) -> str:
        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError("prompt must be a non-empty string")
        if len(prompt) > 100_000:
            raise ValueError("prompt exceeds 100000 character limit")
        if not self.model_path or not self.model_path.is_file():
            raise InferenceError("Set ASTRA_MODEL_PATH to an existing local GGUF model file.")
        if not self.available():
            raise InferenceError(f"Local CLI executable not found: {self.executable}")
        if not 1 <= max_tokens <= 4096:
            raise ValueError("max_tokens must be between 1 and 4096")
        command = [
            self.executable, "-m", str(self.model_path), "-p", prompt,
            "-n", str(max_tokens), "-t", str(self.threads),
            "-c", str(self.context_size), "--single-turn",
        ]
        try:
            result = subprocess.run(command, capture_output=True, text=True,
                                    timeout=self.timeout, check=False, shell=False)
        except subprocess.TimeoutExpired as exc:
            raise InferenceError("Local model inference timed out.") from exc
        except OSError as exc:
            raise InferenceError(f"Could not start local model CLI: {exc}") from exc
        if result.returncode:
            detail = result.stderr.strip()[:4000]
            raise InferenceError(detail or "Local model CLI failed.")
        return result.stdout.strip()
