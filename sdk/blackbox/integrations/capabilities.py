"""Explicit instrumentation helpers for skills, MCP tools, connectors, and tools."""
from __future__ import annotations
import inspect
from time import perf_counter
from typing import Any, Callable, TypeVar
from ..tracer import TraceRecorder

T = TypeVar("T")
_ALLOWED = {"skill", "mcp_tool", "connector", "tool"}

class CapabilityInstrumentor:
    """Wrap a real capability call and record its outcome in a trace.

    Inputs and outputs are omitted by default. Set capture_payloads=True only
    when the values are safe and appropriate to store in local trace storage.
    """
    def __init__(self, trace: TraceRecorder, *, capture_payloads: bool = False) -> None:
        self.trace = trace
        self.capture_payloads = capture_payloads

    def call(self, function: Callable[..., T], *, name: str, capability_type: str = "tool",
             provider: str | None = None, args: tuple[Any, ...] = (),
             kwargs: dict[str, Any] | None = None,
             metadata: dict[str, Any] | None = None) -> T:
        if capability_type not in _ALLOWED:
            raise ValueError(f"capability_type must be one of {sorted(_ALLOWED)}")
        safe_input = {"argument_count": len(args), "keyword_names": sorted(kwargs or {})}
        if self.capture_payloads:
            safe_input = {"args": args, "kwargs": kwargs or {}}
        started = perf_counter()
        try:
            result = function(*args, **(kwargs or {}))
        except Exception as exc:
            self.trace.record("capability.called", name=name, status="error",
                input=safe_input, error={"type": type(exc).__name__, "message": str(exc)},
                duration_ms=(perf_counter()-started)*1000, metadata=metadata,
                capability_type=capability_type, provider=provider)
            raise
        output = result if self.capture_payloads else {"result_type": type(result).__name__}
        self.trace.record("capability.called", name=name, status="success",
            input=safe_input, output=output, duration_ms=(perf_counter()-started)*1000,
            metadata=metadata, capability_type=capability_type, provider=provider)
        return result

    async def call_async(self, function: Callable[..., Any], *, name: str,
                         capability_type: str = "tool", provider: str | None = None,
                         args: tuple[Any, ...] = (), kwargs: dict[str, Any] | None = None,
                         metadata: dict[str, Any] | None = None) -> Any:
        if capability_type not in _ALLOWED:
            raise ValueError(f"capability_type must be one of {sorted(_ALLOWED)}")
        safe_input = {"argument_count": len(args), "keyword_names": sorted(kwargs or {})}
        if self.capture_payloads:
            safe_input = {"args": args, "kwargs": kwargs or {}}
        started = perf_counter()
        try:
            result = function(*args, **(kwargs or {}))
            if inspect.isawaitable(result):
                result = await result
        except Exception as exc:
            self.trace.record("capability.called", name=name, status="error",
                input=safe_input, error={"type": type(exc).__name__, "message": str(exc)},
                duration_ms=(perf_counter()-started)*1000, metadata=metadata,
                capability_type=capability_type, provider=provider)
            raise
        output = result if self.capture_payloads else {"result_type": type(result).__name__}
        self.trace.record("capability.called", name=name, status="success",
            input=safe_input, output=output, duration_ms=(perf_counter()-started)*1000,
            metadata=metadata, capability_type=capability_type, provider=provider)
        return result
