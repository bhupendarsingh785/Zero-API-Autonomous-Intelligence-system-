"""Registered, bounded local tools. No arbitrary shell execution."""
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Any
from .policy import Policy

@dataclass(frozen=True)
class ToolSpec:
    name: str
    handler: Callable[..., Any]
    requires_approval: bool = False

class ToolError(RuntimeError):
    pass

class ToolRegistry:
    def __init__(self, policy: Policy | None = None):
        self.policy = policy or Policy()
        self._tools: dict[str, ToolSpec] = {}

    def register(self, spec: ToolSpec):
        if spec.name in self._tools:
            raise ValueError(f"duplicate tool: {spec.name}")
        self._tools[spec.name] = spec

    def call(self, name: str, args: dict, approved: bool = False):
        spec = self._tools.get(name)
        if spec is None:
            raise ToolError(f"unregistered tool: {name}")
        if spec.requires_approval and not approved:
            raise ToolError(f"approval required for tool: {name}")
        decision = self.policy.check(name, approved=approved, registered=True)
        if not decision.allowed:
            raise ToolError(decision.reason)
        if not isinstance(args, dict):
            raise TypeError("tool args must be a dictionary")
        return spec.handler(**args)

class Workspace:
    """Resolve file operations inside one configured workspace root."""
    def __init__(self, root: Path):
        self.root = root.expanduser().resolve()
        self.root.mkdir(parents=True, exist_ok=True)

    def resolve(self, relative_path: str) -> Path:
        candidate = (self.root / relative_path).resolve()
        if candidate != self.root and self.root not in candidate.parents:
            raise ToolError("path escapes the workspace")
        return candidate

    def read_text(self, relative_path: str, max_bytes: int = 1_000_000) -> str:
        path = self.resolve(relative_path)
        if not path.is_file():
            raise FileNotFoundError(relative_path)
        if path.stat().st_size > max_bytes:
            raise ToolError("file exceeds read limit")
        return path.read_text(encoding="utf-8")

    def write_text(self, relative_path: str, content: str, approved: bool = False):
        if not approved:
            raise ToolError("workspace writes require explicit approval")
        path = self.resolve(relative_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return path
