"""HTTP client for sending observable traces to Agent Black Box."""

from __future__ import annotations

import json
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class BlackBoxClient:
    """Send completed TraceRecorder objects to an Agent Black Box API."""

    def __init__(self, base_url: str = "http://127.0.0.1:8000", *, timeout: float = 10.0) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def send_trace(self, trace: Any) -> dict[str, Any]:
        """POST a TraceRecorder or trace dictionary and return the API response."""
        payload = trace.to_dict() if hasattr(trace, "to_dict") else trace
        if not isinstance(payload, dict):
            raise TypeError("trace must be a TraceRecorder or dictionary")

        body = json.dumps(payload).encode("utf-8")
        request = Request(
            f"{self.base_url}/api/v1/traces",
            data=body,
            headers={"Content-Type": "application/json", "Accept": "application/json"},
            method="POST",
        )
        try:
            with urlopen(request, timeout=self.timeout) as response:
                return json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"Agent Black Box API returned HTTP {exc.code}: {detail}") from exc
        except URLError as exc:
            raise ConnectionError(
                f"Could not reach Agent Black Box API at {self.base_url}. "
                "Make sure the backend is running."
            ) from exc
