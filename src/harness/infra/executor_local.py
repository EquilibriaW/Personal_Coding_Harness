
from __future__ import annotations

import subprocess
from typing import Dict, Optional

from ..ports.executor import ExecRequest, ExecResult


class LocalExecutor:
    """Execute commands on the host via subprocess.

    This backend is for development and should not be trusted for running untrusted code.
    """

    def exec(self, req: ExecRequest) -> ExecResult:
        p = subprocess.run(
            ["bash", "-lc", req.command],
            cwd=req.cwd,
            text=True,
            capture_output=True,
            timeout=req.timeout_seconds,
            env={**(req.env or {})},
        )
        return ExecResult(exit_code=p.returncode, stdout=p.stdout, stderr=p.stderr)
