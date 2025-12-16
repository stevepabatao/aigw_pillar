from __future__ import annotations
import time
import uuid
import logging
from dataclasses import dataclass, field
from typing import Any, Dict, Optional, Callable

log = logging.getLogger("aigw_pillars")

See = Dict[str, Any]


@dataclass
class Span:
    name: str
    trace_id: str
    span_id: str = field(default_factory=lambda: uuid.uuid4().hex)
    parent_span_id: Optional[str] = None
    start_ns: int = field(default_factory=time.time_ns)
    end_ns: Optional[int] = None
    attrs: See = field(default_factory=dict)

    def end(self, **attrs: Any) -> None:
        self.end_ns = time.time_ns()
        self.attrs.update(attrs)

    @property
    def duration_ms(self) -> Optional[float]:
        if self.end_ns is None:
            return None
        return (self.end_ns - self.start_ns) / 1_000_000.0


class Tracer:
    """
    Minimal tracer that can be replaced by OpenTelemetry, LangSmith, etc.
    """

    def __init__(self, sink: Optional[Callable[[Span], None]] = None):
        self._sink = sink

    def start_span(
        self, name: str, trace_id: Optional[str] = None, parent: Optional[Span] = None, **attrs: Any
    ) -> Span:
        trace_id = trace_id or uuid.uuid4().hex
        sp = Span(name=name, trace_id=trace_id, parent_span_id=parent.span_id if parent else None, attrs=dict(attrs))
        return sp

    def end_span(self, span: Span, **attrs: Any) -> None:
        span.end(**attrs)
        if self._sink:
            try:
                self._sink(span)
            except Exception:
                log.exception("Tracer sink failed")
        else:
            # Default debug logging
            log.debug(
                "span_end name=%s trace=%s span=%s parent=%s dur_ms=%.2f attrs=%s",
                span.name,
                span.trace_id,
                span.span_id,
                span.parent_span_id,
                span.duration_ms or -1.0,
                span.attrs,
            )
