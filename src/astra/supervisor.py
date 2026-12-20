"""Bounded orchestration for explicitly supplied, validated task steps."""
from dataclasses import dataclass
from typing import Callable
from .tasks import TaskManager, TaskState
from .tools import ToolRegistry

@dataclass(frozen=True)
class Step:
    tool: str
    args: dict
    description: str

class PlanError(ValueError):
    pass

class Supervisor:
    def __init__(self, tasks: TaskManager, tools: ToolRegistry, max_steps: int = 12):
        if not 1 <= max_steps <= 100:
            raise ValueError("max_steps must be between 1 and 100")
        self.tasks = tasks
        self.tools = tools
        self.max_steps = max_steps

    def validate_plan(self, steps: list[Step]) -> list[Step]:
        if not steps:
            raise PlanError("plan must contain at least one step")
        if len(steps) > self.max_steps:
            raise PlanError("plan exceeds configured step budget")
        for index, step in enumerate(steps):
            if not isinstance(step, Step) or not step.tool or not isinstance(step.args, dict):
                raise PlanError(f"invalid step at index {index}")
            if not step.description.strip():
                raise PlanError(f"step {index} needs a description")
        return steps

    def execute(self, task_id: int, steps: list[Step], approvals: set[int] | None = None):
        plan = self.validate_plan(steps)
        approvals = approvals or set()
        self.tasks.transition(task_id, TaskState.PLANNING)
        self.tasks.checkpoint(task_id, 0, "plan_validated",
                              {"steps": [{"tool": s.tool, "description": s.description} for s in plan]})
        self.tasks.transition(task_id, TaskState.READY)
        outputs = []
        self.tasks.transition(task_id, TaskState.RUNNING)
        try:
            for index, step in enumerate(plan, start=1):
                output = self.tools.call(step.tool, step.args, approved=index in approvals)
                outputs.append({"step": index, "tool": step.tool, "output": output})
                self.tasks.checkpoint(task_id, index, "step_completed",
                                      {"outputs": outputs, "next_step": index + 1})
            self.tasks.transition(task_id, TaskState.VERIFYING)
            self.tasks.transition(task_id, TaskState.COMPLETED)
            return outputs
        except Exception as exc:
            self.tasks.transition(task_id, TaskState.FAILED)
            self.tasks.store.audit(task_id, "task.failed", {"error_type": type(exc).__name__,
                                                            "message": str(exc)})
            raise
