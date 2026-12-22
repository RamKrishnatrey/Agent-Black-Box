"""Typed event structures for observable agent execution."""
from __future__ import annotations
from datetime import datetime, timezone
from typing import Any, Literal
from uuid import uuid4

EventStatus = Literal["started", "success", "error"]
CapabilityType = Literal["skill", "mcp_tool", "connector", "tool", "model"]


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class TraceEvent:
    """A JSON-serializable record of one explicitly observed event."""

    def __init__(
        self, *, trace_id: str, event_type: str, name: str,
        status: EventStatus = "success", input: Any = None, output: Any = None,
        error: dict[str, str] | None = None, duration_ms: float | None = None,
        metadata: dict[str, Any] | None = None,
        capability_type: CapabilityType | None = None,
        provider: str | None = None, model: str | None = None,
    ) -> None:
        if not event_type.strip():
            raise ValueError("event_type cannot be empty")
        if not name.strip():
            raise ValueError("name cannot be empty")
        if status not in {"started", "success", "error"}:
            raise ValueError("status must be started, success, or error")
        if duration_ms is not None and duration_ms < 0:
            raise ValueError("duration_ms cannot be negative")
        if capability_type not in {None, "skill", "mcp_tool", "connector", "tool", "model"}:
            raise ValueError("unsupported capability_type")
        self.event_id = str(uuid4())
        self.trace_id = trace_id
        self.event_type = event_type
        self.name = name
        self.timestamp = utc_now()
        self.status = status
        self.input = input
        self.output = output
        self.error = error
        self.duration_ms = duration_ms
        self.metadata = metadata or {}
        self.capability_type = capability_type
        self.provider = provider
        self.model = model

    def to_dict(self) -> dict[str, Any]:
        return {
            "event_id": self.event_id, "trace_id": self.trace_id,
            "event_type": self.event_type, "name": self.name,
            "timestamp": self.timestamp.isoformat(), "status": self.status,
            "input": self.input, "output": self.output, "error": self.error,
            "duration_ms": self.duration_ms, "metadata": self.metadata,
            "capability_type": self.capability_type,
            "provider": self.provider, "model": self.model,
        }
