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
    argument_schema: dict | None = None

class ToolError(RuntimeError):
    pass

_TYPE_MAP = {
    "object": dict, "array": list, "string": str, "integer": int,
    "number": (int, float), "boolean": bool, "null": type(None),
}

def validate_arguments(args: dict, schema: dict | None) -> None:
    """Validate a deliberately small JSON-schema subset; reject unknown keys by default."""
    if not isinstance(args, dict):
        raise ToolError("tool args must be a dictionary")
    if schema is None:
        return
    if schema.get("type", "object") != "object":
        raise ToolError("tool argument schema must describe an object")
    properties = schema.get("properties", {})
    required = schema.get("required", [])
    if not isinstance(properties, dict) or not isinstance(required, list):
        raise ToolError("invalid trusted tool schema")
    missing = set(required) - args.keys()
    if missing:
        raise ToolError(f"missing required arguments: {', '.join(sorted(missing))}")
    if schema.get("additionalProperties", False) is False:
        unknown = args.keys() - properties.keys()
        if unknown:
            raise ToolError(f"unknown arguments: {', '.join(sorted(unknown))}")
    for key, value in args.items():
        rule = properties.get(key)
        if rule is None:
            continue
        expected = rule.get("type")
        expected_type = _TYPE_MAP.get(expected)
        if expected_type is None:
            raise ToolError(f"unsupported schema type for {key}: {expected}")
        if expected == "integer":
            valid = type(value) is int
        elif expected == "number":
            valid = type(value) in (int, float)
        elif expected == "boolean":
            valid = type(value) is bool
        else:
            valid = isinstance(value, expected_type)
        if not valid:
            raise ToolError(f"argument {key} must be {expected}")
        if isinstance(value, (str, list, dict)):
            if "maxLength" in rule and len(value) > rule["maxLength"]:
                raise ToolError(f"argument {key} exceeds maxLength")
            if "minLength" in rule and len(value) < rule["minLength"]:
                raise ToolError(f"argument {key} is below minLength")
        if "enum" in rule and value not in rule["enum"]:
            raise ToolError(f"argument {key} is not an allowed value")

class ToolRegistry:
    def __init__(self, policy: Policy | None = None):
        self.policy = policy or Policy()
        self._tools: dict[str, ToolSpec] = {}

    def register(self, spec: ToolSpec):
        if not spec.name or not isinstance(spec.name, str):
            raise ValueError("tool name must be a non-empty string")
        if spec.name in self._tools:
            raise ValueError(f"duplicate tool: {spec.name}")
        if not callable(spec.handler):
            raise ValueError("tool handler must be callable")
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
        validate_arguments(args, spec.argument_schema)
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
