
from __future__ import annotations

from typing import Any, Dict, Optional

from ..ports.tracer import Span


class LangSmithTracer:
    """LangSmith-backed tracer.

    This adapter is designed to be implemented using the `langsmith` Python SDK.

    Design constraints:
    - Best-effort: tracing must never break harness execution.
    - Redaction: never send secrets.
    - Structured: map harness concepts (task attempt, check step, review) onto run trees.

    Implementation hints (do not treat as final API):
    - Use `langsmith.Client` to create/update runs OR use RunTree helpers.
    - Project name should come from config/env.
    """

    def __init__(self, *, project_name: str) -> None:
        self._project_name = project_name
        # Lazy import to keep tests lightweight.
        # from langsmith import Client
        # self._client = Client()
        self._client = None  # type: ignore[assignment]

    def start_span(
        self,
        *,
        name: str,
        run_type: str,
        inputs: Dict[str, Any],
        parent: Optional[Span] = None,
        metadata: Optional[Dict[str, Any]] = None,
        tags: Optional[list[str]] = None,
    ) -> Span:
        # TODO: Implement with langsmith Client.create_run (or RunTree).
        # Return a Span handle with the run_id from LangSmith.
        raise NotImplementedError("Implement LangSmithTracer using the langsmith SDK.")

    def end_span(
        self,
        span: Span,
        *,
        outputs: Optional[Dict[str, Any]] = None,
        error: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        # TODO: Implement with Client.update_run (end_time/outputs/error).
        raise NotImplementedError("Implement LangSmithTracer using the langsmith SDK.")

    def flush(self) -> None:
        # TODO: If SDK uses background threads/batching, ensure pending data is flushed.
        return None
