
from __future__ import annotations

from pathlib import Path

from harness.plan import load_plan, validate_plan_schema


def test_example_plan_conforms_to_schema():
    plan_path = Path("docs/plans/harness.plan.yml")
    plan = load_plan(plan_path)
    validate_plan_schema(plan)
