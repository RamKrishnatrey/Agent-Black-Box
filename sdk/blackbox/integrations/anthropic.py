"""Instrumentation for the official Anthropic Python client."""
from __future__ import annotations
from time import perf_counter
from typing import Any
from ..client import BlackBoxClient
from ..tracer import TraceRecorder

class AnthropicInstrumentor:
    """Record Anthropic Messages API calls made through an existing client."""
    def __init__(self, client: Any, trace: TraceRecorder, blackbox: BlackBoxClient,
                 *, capture_content: bool = False) -> None:
        self.client, self.trace, self.blackbox = client, trace, blackbox
        self.capture_content = capture_content

    def messages_create(self, **kwargs: Any) -> Any:
        model = str(kwargs.get("model") or "unknown")
        messages = kwargs.get("messages") or []
        safe_input = {"model": model, "message_count": len(messages),
                      "max_tokens": kwargs.get("max_tokens")}
        if self.capture_content:
            safe_input["messages"] = messages
        started = perf_counter()
        try:
            response = self.client.messages.create(**kwargs)
        except Exception as exc:
            self.trace.record("model.request", name="anthropic.messages",
                status="error", input=safe_input,
                error={"type": type(exc).__name__, "message": str(exc)},
                duration_ms=(perf_counter()-started)*1000,
                capability_type="model", provider="anthropic", model=model)
            raise
        usage = getattr(response, "usage", None)
        usage_data = None if usage is None else {
            "input_tokens": getattr(usage, "input_tokens", None),
            "output_tokens": getattr(usage, "output_tokens", None)}
        blocks = getattr(response, "content", []) or []
        texts = [getattr(block, "text", None) for block in blocks
                 if getattr(block, "type", None) == "text"]
        safe_output = {"usage": usage_data, "stop_reason": getattr(response, "stop_reason", None),
                       "content_block_count": len(blocks)}
        if self.capture_content:
            safe_output["text"] = texts
        self.trace.record("model.response", name="anthropic.messages", status="success",
            input=safe_input, output=safe_output,
            duration_ms=(perf_counter()-started)*1000,
            metadata={"usage": usage_data} if usage_data else {},
            capability_type="model", provider="anthropic", model=model)
        return response

    def send(self) -> dict[str, Any]:
        if self.trace.status == "running":
            self.trace.finish()
        return self.blackbox.send_trace(self.trace)
