from __future__ import annotations
import sys
from pathlib import Path
from time import sleep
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
    event = trace.record("tool.called", name="search", input={"query":"agent observability"}, output={"hits":2}, duration_ms=14.2)
    assert event.trace_id == trace.trace_id
    assert event.to_dict()["input"] == {"query":"agent observability"}
    assert event.to_dict()["output"] == {"hits":2}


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


def test_capture_records_output_and_duration() -> None:
    trace = TraceRecorder("capture demo")
    def tool(query: str) -> dict[str, str]:
        sleep(0.01)
        return {"answer": query.upper()}
    result = trace.capture("tool.called", name="uppercase_tool", function=tool, args=("hello",), input={"query":"hello"})
    event = trace.events[-1]
    assert result == {"answer":"HELLO"}
    assert event.status == "success"
    assert event.to_dict()["output"] == {"answer":"HELLO"}
    assert event.duration_ms is not None and event.duration_ms >= 5


def test_capture_records_and_reraises_errors() -> None:
    trace = TraceRecorder("error demo")
    def broken_tool() -> None:
        raise ValueError("tool unavailable")
    with pytest.raises(ValueError, match="tool unavailable"):
        trace.capture("tool.called", name="broken_tool", function=broken_tool)
    event = trace.events[-1]
    assert event.status == "error"
    assert event.to_dict()["error"] == {"type":"ValueError","message":"tool unavailable"}
    assert event.duration_ms is not None


def test_capability_metadata_is_serialized() -> None:
    trace = TraceRecorder("provider demo")
    trace.record("capability.called", name="web_search", capability_type="mcp_tool", provider="anthropic", model="claude-sonnet")
    event = trace.to_dict()["events"][-1]
    assert event["capability_type"] == "mcp_tool"
    assert event["provider"] == "anthropic"
    assert event["model"] == "claude-sonnet"


def test_capture_records_skill_and_connector_identity() -> None:
    trace = TraceRecorder("capability demo")
    trace.capture("capability.called", name="gmail_search", function=lambda: {"messages": 2},
                  capability_type="connector", provider="google", metadata={"connector":"gmail"})
    event = trace.to_dict()["events"][-1]
    assert event["capability_type"] == "connector"
    assert event["metadata"]["connector"] == "gmail"
