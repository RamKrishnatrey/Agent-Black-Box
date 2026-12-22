"""Local recorder for observable AI-agent execution events."""

from __future__ import annotations

from time import perf_counter
from typing import Any, Callable, TypeVar
from uuid import uuid4

from .events import TraceEvent, utc_now

T = TypeVar("T")


class TraceRecorder:
    """Collect events belonging to one agent run.

    The application must explicitly report events. This class does not inspect
    model internals or expose hidden reasoning.
    """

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
        self,
        event_type: str,
        *,
        name: str,
        status: str = "success",
        input: Any = None,
        output: Any = None,
        error: dict[str, str] | None = None,
        duration_ms: float | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> TraceEvent:
        event = TraceEvent(
            trace_id=self.trace_id,
            event_type=event_type,
            name=name,
            status=status,  # type: ignore[arg-type]
            input=input,
            output=output,
            error=error,
            duration_ms=duration_ms,
            metadata=metadata,
        )
        self.events.append(event)
        return event

    def capture(
        self,
        event_type: str,
        *,
        name: str,
        function: Callable[..., T],
        input: Any = None,
        metadata: dict[str, Any] | None = None,
        args: tuple[Any, ...] = (),
        kwargs: dict[str, Any] | None = None,
    ) -> T:
        """Run a callable and record its observable result, error, and duration.

        The callable is executed exactly once. Exceptions are recorded and
        re-raised unchanged so application error handling remains in control.
        """
        if self.status != "running":
            raise RuntimeError("cannot capture events after a trace has finished")

        started = perf_counter()
        try:
            output = function(*args, **(kwargs or {}))
        except Exception as exc:
            elapsed_ms = (perf_counter() - started) * 1000
            self.record(
                event_type,
                name=name,
                status="error",
                input=input,
                error={"type": type(exc).__name__, "message": str(exc)},
                duration_ms=elapsed_ms,
                metadata=metadata,
            )
            raise
        elapsed_ms = (perf_counter() - started) * 1000
        self.record(
            event_type,
            name=name,
            status="success",
            input=input,
            output=output,
            duration_ms=elapsed_ms,
            metadata=metadata,
        )
        return output

    def finish(self, *, status: str = "success") -> TraceEvent:
        if self.status != "running":
            raise RuntimeError("trace has already finished")
        if status not in {"success", "error"}:
            raise ValueError("trace status must be success or error")

        self.status = status
        self.finished_at = utc_now()
        event_type = "trace.completed" if status == "success" else "trace.failed"
        return self.record(
            event_type,
            name=self.name,
            status=status,
            metadata={"finished_at": self.finished_at.isoformat()},
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "trace_id": self.trace_id,
            "name": self.name,
            "started_at": self.started_at.isoformat(),
            "finished_at": self.finished_at.isoformat() if self.finished_at else None,
            "status": self.status,
            "events": [event.to_dict() for event in self.events],
        }
