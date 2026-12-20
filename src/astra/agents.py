"""Small role-based agent interfaces; all roles share one local inference adapter."""
from dataclasses import dataclass
from .inference import LocalCLIModel

@dataclass
class Agent:
    role: str
    model: LocalCLIModel

    def run(self, task: str) -> str:
        prompt = f"You are ASTRA's {self.role} agent.\nTask: {task}\nRespond with concise, verifiable output."
        return self.model.generate(prompt)

def default_agents(model: LocalCLIModel) -> dict[str, Agent]:
    return {role: Agent(role, model) for role in ("planner", "researcher", "coder", "reviewer")}
