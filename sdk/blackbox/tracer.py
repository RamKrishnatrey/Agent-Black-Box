"""Local recorder for observable AI-agent execution events."""

from __future__ import annotations

from typing import Any
from uuid import uuid4

from .events import TraceEvent, utc_now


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
