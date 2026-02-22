
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict

import yaml
from jsonschema import Draft202012Validator


def load_plan(path: Path) -> Dict[str, Any]:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"Plan file must parse to a mapping/object: {path}")
    return data


def _plan_schema_path() -> Path:
    return Path(__file__).resolve().parents[2] / "schemas" / "plan.schema.json"


def validate_plan_schema(plan: Dict[str, Any]) -> None:
    schema = json.loads(_plan_schema_path().read_text(encoding="utf-8"))
    v = Draft202012Validator(schema)
    errors = sorted(v.iter_errors(plan), key=lambda e: list(e.path))
    if errors:
        msg_lines = ["Plan schema validation failed:"]
        for e in errors[:20]:
            loc = "/".join(map(str, e.path)) or "(root)"
            msg_lines.append(f"- {loc}: {e.message}")
        if len(errors) > 20:
            msg_lines.append(f"... and {len(errors) - 20} more")
        raise ValueError("\n".join(msg_lines))
