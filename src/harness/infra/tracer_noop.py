
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Optional

from ..ports.tracer import Span


class NoopTracer:
    """A tracer that does nothing. Useful for tests and offline runs."""

    _i: int

    def __init__(self) -> None:
        self._i = 0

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
        self._i += 1
        return Span(id=f"noop-{self._i}", name=name, run_type=run_type, parent_id=parent.id if parent else None)

    def end_span(
        self,
        span: Span,
        *,
        outputs: Optional[Dict[str, Any]] = None,
        error: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        return None

    def flush(self) -> None:
        return None
