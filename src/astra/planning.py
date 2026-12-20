"""Strict parser for untrusted model-generated task plans.

The parser accepts JSON only. It never interprets model output as Python or shell code.
"""
import json
from .supervisor import Step, PlanError

def parse_plan(raw: str, max_steps: int = 12, max_chars: int = 50_000) -> list[Step]:
    if not isinstance(raw, str) or not raw.strip():
        raise PlanError("model plan is empty")
    if len(raw) > max_chars:
        raise PlanError("model plan exceeds character budget")
    if not 1 <= max_steps <= 100:
        raise ValueError("max_steps must be between 1 and 100")
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise PlanError(f"model plan is not valid JSON: {exc.msg}") from exc
    if isinstance(payload, dict):
        if set(payload) != {"steps"}:
            raise PlanError("plan object must contain only the 'steps' field")
        payload = payload["steps"]
    if not isinstance(payload, list) or not payload:
        raise PlanError("plan must be a non-empty array of steps")
    if len(payload) > max_steps:
        raise PlanError("plan exceeds configured step budget")
    steps = []
    for index, item in enumerate(payload):
        if not isinstance(item, dict) or set(item) != {"tool", "args", "description"}:
            raise PlanError(f"step {index} must contain exactly tool, args, description")
        tool, args, description = item["tool"], item["args"], item["description"]
        if not isinstance(tool, str) or not tool or len(tool) > 128:
            raise PlanError(f"step {index} has an invalid tool name")
        if not isinstance(args, dict):
            raise PlanError(f"step {index} args must be an object")
        if not isinstance(description, str) or not description.strip() or len(description) > 500:
            raise PlanError(f"step {index} has an invalid description")
        steps.append(Step(tool=tool, args=args, description=description))
    return steps
