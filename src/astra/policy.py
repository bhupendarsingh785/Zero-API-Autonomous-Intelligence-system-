"""Policy decisions for registered tools; model output never grants permissions."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Decision:
    allowed: bool
    reason: str

class Policy:
    SAFE_TOOLS = {"memory.read", "memory.write", "model.generate"}

    def check(self, tool_name: str, approved: bool = False, registered: bool = False) -> Decision:
        if tool_name in self.SAFE_TOOLS:
            return Decision(True, "tool is in the local safe allowlist")
        if approved:
            return Decision(True, "explicit approval supplied")
        if registered:
            return Decision(True, "tool is explicitly registered by trusted application code")
        return Decision(False, "tool is not registered or allowlisted; explicit approval required")
