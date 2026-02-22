
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Optional, Protocol


@dataclass(frozen=True)
class ExecRequest:
    command: str
    cwd: str
    timeout_seconds: Optional[int] = None
    env: Optional[Dict[str, str]] = None


@dataclass(frozen=True)
class ExecResult:
    exit_code: int
    stdout: str
    stderr: str


class Executor(Protocol):
    """Abstract command execution backend.

    This is the boundary between harness logic and the execution environment.
    Implementations can be:
    - local subprocess
    - container
    - Firecracker microVM
    - E2B remote sandbox
    """

    def exec(self, req: ExecRequest) -> ExecResult: ...
