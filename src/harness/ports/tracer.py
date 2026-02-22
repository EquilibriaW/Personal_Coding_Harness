
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Optional, Protocol


@dataclass(frozen=True)
class Span:
    """Opaque handle for a span/run."""
    id: str
    name: str
    run_type: str
    parent_id: Optional[str] = None


class Tracer(Protocol):
    """Tracing backend for harness operations.

    This is intentionally *not* coupled to any specific tracing vendor.
    Implementations:
    - LangSmith
    - No-op (tests/offline)
    """

    def start_span(
        self,
        *,
        name: str,
        run_type: str,
        inputs: Dict[str, Any],
        parent: Optional[Span] = None,
        metadata: Optional[Dict[str, Any]] = None,
        tags: Optional[list[str]] = None,
    ) -> Span: ...

    def end_span(
        self,
        span: Span,
        *,
        outputs: Optional[Dict[str, Any]] = None,
        error: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None: ...

    def flush(self) -> None: ...
