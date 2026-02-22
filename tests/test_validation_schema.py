
from __future__ import annotations

import json
from pathlib import Path
from tempfile import TemporaryDirectory
from datetime import datetime, timezone

from harness.validation import validate_validation_json


def test_validation_schema_accepts_minimal_valid_payload():
    with TemporaryDirectory() as td:
        p = Path(td) / "validation.json"
        now = datetime.now(timezone.utc).isoformat()
        payload = {
            "schema_version": 2,
            "run_id": "20250101T000000Z-abc123",
            "profile": {"path": "backpressure/profiles/harness.yml", "name": "harness"},
            "trace": None,
            "started_at": now,
            "ended_at": now,
            "duration_seconds": 0.0,
            "cwd": "/tmp/repo",
            "git": {"branch": "main", "head_sha": "deadbeef", "is_dirty": False, "diffstat": ""},
            "environment": {"python_version": "3.11.0", "platform": "Linux", "executable": "python", "argv": []},
            "steps": [
                {
                    "name": "compile",
                    "tier": "build",
                    "command": "python -m compileall -q src",
                    "status": "pass",
                    "exit_code": 0,
                    "started_at": now,
                    "ended_at": now,
                    "duration_seconds": 0.0,
                    "stdout_path": "",
                    "stderr_path": "",
                    "excerpt": "",
                    "artifacts": [],
                    "skip_reason": None,
                }
            ],
            "summary": {
                "status": "pass",
                "failed_step": None,
                "warnings": [],
                "artifacts_dir": "/tmp/artifacts",
                "validation_json": "/tmp/artifacts/validation.json",
                "failure_packet": None,
            },
        }
        p.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        validate_validation_json(p)
