"""Aggregate trace data into developer-facing observability metrics."""

from collections import Counter, defaultdict
from typing import Any


def summarize_traces(traces: list[dict[str, Any]]) -> dict[str, Any]:
    total = len(traces)
    successful = sum(trace.get("status") == "success" for trace in traces)
    failed = sum(trace.get("status") == "error" for trace in traces)
    running = sum(trace.get("status") == "running" for trace in traces)

    event_count = 0
    timed_events: list[float] = []
    tool_durations: dict[str, list[float]] = defaultdict(list)
    error_counts: Counter[str] = Counter()

    for trace in traces:
        for event in trace.get("events", []):
            event_count += 1
            duration = event.get("duration_ms")
            if isinstance(duration, (int, float)) and duration >= 0:
                timed_events.append(float(duration))
                if event.get("event_type") == "tool.called":
                    tool_durations[event.get("name") or "unknown"].append(float(duration))

            error = event.get("error")
            if isinstance(error, dict):
                error_type = error.get("type") or "UnknownError"
                error_counts[str(error_type)] += 1

    slowest_tools = [
        {
            "name": name,
            "calls": len(values),
            "avg_duration_ms": round(sum(values) / len(values), 2),
            "max_duration_ms": round(max(values), 2),
        }
        for name, values in tool_durations.items()
    ]
    slowest_tools.sort(key=lambda item: item["avg_duration_ms"], reverse=True)

    return {
        "total_traces": total,
        "total_events": event_count,
        "successful_traces": successful,
        "failed_traces": failed,
        "running_traces": running,
        "success_rate": round(successful / total * 100, 2) if total else 0.0,
        "failure_rate": round(failed / total * 100, 2) if total else 0.0,
        "avg_event_duration_ms": round(sum(timed_events) / len(timed_events), 2) if timed_events else 0.0,
        "errors_by_type": [
            {"type": error_type, "count": count}
            for error_type, count in error_counts.most_common()
        ],
        "slowest_tools": slowest_tools[:10],
    }
