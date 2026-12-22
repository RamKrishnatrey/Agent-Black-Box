"""Local recorder for observable AI-agent execution events."""
from __future__ import annotations
from time import perf_counter
from typing import Any, Callable, TypeVar
from uuid import uuid4
from .events import TraceEvent, utc_now

T = TypeVar("T")


class TraceRecorder:
    """Collect explicitly reported application events, never hidden model reasoning."""
    def __init__(self, name: str, *, trace_id: str | None = None) -> None:
        if not name.strip():
            raise ValueError("trace name cannot be empty")
        self.trace_id = trace_id or str(uuid4())
        self.name = name
        self.started_at = utc_now()
        self.finished_at = None
        self.status = "running"
        self.events: list[TraceEvent] = []
        self.record("trace.started", name=name, status="success")

    def record(
        self, event_type: str, *, name: str, status: str = "success",
        input: Any = None, output: Any = None,
        error: dict[str, str] | None = None, duration_ms: float | None = None,
        metadata: dict[str, Any] | None = None,
        capability_type: str | None = None,
        provider: str | None = None, model: str | None = None,
    ) -> TraceEvent:
        event = TraceEvent(
            trace_id=self.trace_id, event_type=event_type, name=name,
            status=status, input=input, output=output, error=error,
            duration_ms=duration_ms, metadata=metadata,
            capability_type=capability_type, provider=provider, model=model,
        )
        self.events.append(event)
        return event

    def capture(
        self, event_type: str, *, name: str, function: Callable[..., T],
        input: Any = None, metadata: dict[str, Any] | None = None,
        args: tuple[Any, ...] = (), kwargs: dict[str, Any] | None = None,
        capability_type: str | None = None,
        provider: str | None = None, model: str | None = None,
    ) -> T:
        """Execute once; record result/error and duration, then re-raise failures."""
        if self.status != "running":
            raise RuntimeError("cannot capture events after a trace has finished")
        started = perf_counter()
        try:
            output = function(*args, **(kwargs or {}))
        except Exception as exc:
            self.record(
                event_type, name=name, status="error", input=input,
                error={"type": type(exc).__name__, "message": str(exc)},
                duration_ms=(perf_counter() - started) * 1000,
                metadata=metadata, capability_type=capability_type,
                provider=provider, model=model,
            )
            raise
        self.record(
            event_type, name=name, status="success", input=input, output=output,
            duration_ms=(perf_counter() - started) * 1000, metadata=metadata,
            capability_type=capability_type, provider=provider, model=model,
        )
        return output

    def finish(self, *, status: str = "success") -> TraceEvent:
        if self.status != "running":
            raise RuntimeError("trace has already finished")
        if status not in {"success", "error"}:
            raise ValueError("trace status must be success or error")
        self.status = status
        self.finished_at = utc_now()
        return self.record(
            "trace.completed" if status == "success" else "trace.failed",
            name=self.name, status=status,
            metadata={"finished_at": self.finished_at.isoformat()},
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "trace_id": self.trace_id, "name": self.name,
            "started_at": self.started_at.isoformat(),
            "finished_at": self.finished_at.isoformat() if self.finished_at else None,
            "status": self.status, "events": [event.to_dict() for event in self.events],
        }
