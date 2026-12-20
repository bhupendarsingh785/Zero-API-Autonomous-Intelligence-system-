import pytest
from astra.planning import parse_plan
from astra.supervisor import PlanError

def test_parse_strict_json_plan():
    plan = parse_plan('{"steps":[{"tool":"math.add","args":{"a":2,"b":3},"description":"add"}]}')
    assert plan[0].tool == "math.add"
    assert plan[0].args == {"a": 2, "b": 3}

@pytest.mark.parametrize("raw", [
    "not json",
    '{"steps":[]}',
    '[{"tool":"x","args":{},"description":"ok","shell":"rm -rf /"}]',
    '[{"tool":"x","args":[],"description":"ok"}]',
    '[{"tool":"","args":{},"description":"ok"}]',
])
def test_rejects_malformed_or_extra_plan_data(raw):
    with pytest.raises(PlanError):
        parse_plan(raw)

def test_plan_size_budget():
    raw = '[{"tool":"x","args":{},"description":"one"},{"tool":"x","args":{},"description":"two"}]'
    with pytest.raises(PlanError):
        parse_plan(raw, max_steps=1)
