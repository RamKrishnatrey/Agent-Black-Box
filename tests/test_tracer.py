from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "sdk"))

from blackbox import TraceEvent, TraceRecorder


def test_trace_starts_with_a_start_event() -> None:
    trace = TraceRecorder("demo", trace_id="trace-test")
    assert trace.trace_id == "trace-test"
    assert trace.status == "running"
    assert trace.events[0].event_type == "trace.started"


def test_record_keeps_structured_input_and_output() -> None:
    trace = TraceRecorder("demo")
    event = trace.record(
        "tool.called",
        name="search",
        input={"query": "agent observability"},
        output={"hits": 2},
        duration_ms=14.2,
    )
    assert event.trace_id == trace.trace_id
    assert event.to_dict()["input"] == {"query": "agent observability"}
    assert event.to_dict()["output"] == {"hits": 2}


def test_event_rejects_negative_duration() -> None:
    with pytest.raises(ValueError, match="duration_ms"):
        TraceEvent(trace_id="t1", event_type="tool.called", name="search", duration_ms=-1)


def test_event_rejects_empty_name() -> None:
    with pytest.raises(ValueError, match="name"):
        TraceEvent(trace_id="t1", event_type="tool.called", name=" ")


def test_finish_marks_trace_successful() -> None:
    trace = TraceRecorder("demo")
    event = trace.finish()
    assert trace.status == "success"
    assert event.event_type == "trace.completed"
    assert trace.to_dict()["finished_at"] is not None


def test_trace_cannot_finish_twice() -> None:
    trace = TraceRecorder("demo")
    trace.finish()
    with pytest.raises(RuntimeError, match="already finished"):
        trace.finish()
