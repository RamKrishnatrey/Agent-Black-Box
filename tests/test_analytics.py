from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from app.services.analytics import summarize_traces


def test_summary_counts_statuses_events_and_errors() -> None:
    result = summarize_traces([
        {
            "status": "success",
            "events": [
                {"event_type": "tool.called", "name": "search", "duration_ms": 20},
                {"event_type": "tool.called", "name": "search", "duration_ms": 40},
            ],
        },
        {
            "status": "error",
            "events": [
                {
                    "event_type": "tool.called",
                    "name": "payments",
                    "duration_ms": 100,
                    "error": {"type": "TimeoutError", "message": "timed out"},
                }
            ],
        },
        {"status": "running", "events": []},
    ])

    assert result["total_traces"] == 3
    assert result["total_events"] == 3
    assert result["successful_traces"] == 1
    assert result["failed_traces"] == 1
    assert result["running_traces"] == 1
    assert result["success_rate"] == 33.33
    assert result["failure_rate"] == 33.33
    assert result["errors_by_type"] == [{"type": "TimeoutError", "count": 1}]
    assert result["slowest_tools"][0]["name"] == "payments"
    assert result["slowest_tools"][0]["avg_duration_ms"] == 100


def test_summary_handles_empty_history() -> None:
    result = summarize_traces([])
    assert result["total_traces"] == 0
    assert result["success_rate"] == 0
    assert result["avg_event_duration_ms"] == 0
    assert result["errors_by_type"] == []
    assert result["slowest_tools"] == []
