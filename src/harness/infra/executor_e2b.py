
from __future__ import annotations

from ..ports.executor import ExecRequest, ExecResult


class E2BExecutor:
    """E2B-backed sandbox executor (Firecracker microVMs).

    This adapter is intentionally a stub in the scaffold. Implement it when you:
    - have an E2B API key configured
    - decide how you sync/mount a worktree into the sandbox
    - decide whether sandboxes are per-task persistent or per-command ephemeral

    Suggested implementation approach:
    - Create or reuse a sandbox session per task
    - Upload/sync the worktree into the sandbox filesystem
    - Run commands with cwd inside the sandbox
    - Capture stdout/stderr and store them as artifacts

    See docs/architecture/sandbox.md for design guidance.
    """

    def __init__(self) -> None:
        # Import optional dependency only when used.
        # from e2b_code_interpreter import Sandbox  # example package
        pass

    def exec(self, req: ExecRequest) -> ExecResult:
        raise NotImplementedError("Implement E2BExecutor using the E2B SDK and sandbox sessions.")
