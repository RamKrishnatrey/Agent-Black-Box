"""Instrumentation for the Google Gen AI Python client."""
from __future__ import annotations
from time import perf_counter
from typing import Any
from ..client import BlackBoxClient
from ..tracer import TraceRecorder

class GeminiInstrumentor:
    """Record Google Gen AI generate_content calls made through an existing client."""
    def __init__(self, client: Any, trace: TraceRecorder, blackbox: BlackBoxClient,
                 *, capture_content: bool = False) -> None:
        self.client, self.trace, self.blackbox = client, trace, blackbox
        self.capture_content = capture_content

    def generate_content(self, *, model: str, contents: Any, **kwargs: Any) -> Any:
        model = str(model)
        safe_input = {"model": model, "content_type": type(contents).__name__}
        if isinstance(contents, (list, tuple)):
            safe_input["content_count"] = len(contents)
        if self.capture_content:
            safe_input["contents"] = contents
        started = perf_counter()
        try:
            response = self.client.models.generate_content(model=model, contents=contents, **kwargs)
        except Exception as exc:
            self.trace.record("model.request", name="google_genai.generate_content",
                status="error", input=safe_input,
                error={"type": type(exc).__name__, "message": str(exc)},
                duration_ms=(perf_counter()-started)*1000,
                capability_type="model", provider="google", model=model)
            raise
        usage = getattr(response, "usage_metadata", None)
        usage_data = None if usage is None else {
            "prompt_tokens": getattr(usage, "prompt_token_count", None),
            "candidate_tokens": getattr(usage, "candidates_token_count", None),
            "total_tokens": getattr(usage, "total_token_count", None)}
        candidates = getattr(response, "candidates", []) or []
        safe_output = {"usage": usage_data, "candidate_count": len(candidates),
                       "finish_reasons": [str(getattr(c, "finish_reason", "")) for c in candidates]}
        if self.capture_content:
            safe_output["text"] = getattr(response, "text", None)
        self.trace.record("model.response", name="google_genai.generate_content",
            status="success", input=safe_input, output=safe_output,
            duration_ms=(perf_counter()-started)*1000,
            metadata={"usage": usage_data} if usage_data else {},
            capability_type="model", provider="google", model=model)
        return response

    def send(self) -> dict[str, Any]:
        if self.trace.status == "running":
            self.trace.finish()
        return self.blackbox.send_trace(self.trace)
