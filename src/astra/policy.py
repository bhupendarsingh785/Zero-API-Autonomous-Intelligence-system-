"""Minimal explicit approval policy for potentially destructive actions."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Decision:
    allowed: bool
    reason: str

class Policy:
    SAFE_TOOLS = {"memory.read", "memory.write", "model.generate"}

    def check(self, tool_name: str, approved: bool = False) -> Decision:
        if tool_name in self.SAFE_TOOLS:
            return Decision(True, "tool is in the local safe allowlist")
        if approved:
            return Decision(True, "explicit approval supplied")
        return Decision(False, "tool is not allowlisted; explicit approval required")
