
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict

from jsonschema import Draft202012Validator


def _validation_schema_path() -> Path:
    return Path(__file__).resolve().parents[2] / "schemas" / "validation.schema.json"


def validate_validation_json(path: Path) -> Dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8"))
    schema = json.loads(_validation_schema_path().read_text(encoding="utf-8"))
    v = Draft202012Validator(schema)
    errors = sorted(v.iter_errors(data), key=lambda e: list(e.path))
    if errors:
        msg_lines = [f"validation.json schema check failed: {path}"]
        for e in errors[:20]:
            loc = "/".join(map(str, e.path)) or "(root)"
            msg_lines.append(f"- {loc}: {e.message}")
        if len(errors) > 20:
            msg_lines.append(f"... and {len(errors) - 20} more")
        raise ValueError("\n".join(msg_lines))
    return data
