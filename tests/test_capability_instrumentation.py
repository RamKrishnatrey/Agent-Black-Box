from __future__ import annotations
import asyncio
import sys
from pathlib import Path
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "sdk"))
from blackbox import TraceRecorder
from blackbox.integrations import CapabilityInstrumentor

def test_mcp_tool_records_metadata_without_payload_by_default():
    trace = TraceRecorder("mcp test")
    observer = CapabilityInstrumentor(trace)
    result = observer.call(lambda query: {"secret": "hidden", "count": 2},
        name="browser.search", capability_type="mcp_tool", provider="browser-mcp",
        kwargs={"query": "private search"})
    event = trace.events[-1].to_dict()
    assert result["count"] == 2
    assert event["capability_type"] == "mcp_tool"
    assert event["provider"] == "browser-mcp"
    assert "private search" not in str(event)
    assert "hidden" not in str(event)
    assert event["input"]["keyword_names"] == ["query"]

def test_skill_can_capture_payload_when_explicitly_enabled():
    trace = TraceRecorder("skill test")
    observer = CapabilityInstrumentor(trace, capture_payloads=True)
    observer.call(lambda value: value.upper(), name="format_skill",
        capability_type="skill", args=("hello",))
    event = trace.events[-1].to_dict()
    assert event["input"]["args"] == ("hello",)
    assert event["output"] == "HELLO"

def test_async_connector_is_recorded():
    async def run():
        trace = TraceRecorder("async connector")
        observer = CapabilityInstrumentor(trace)
        async def connector():
            return {"rows": 3}
        result = await observer.call_async(connector, name="sheets.read",
            capability_type="connector", provider="google")
        assert result == {"rows": 3}
        assert trace.events[-1].to_dict()["capability_type"] == "connector"
    asyncio.run(run())

def test_capability_rejects_unknown_type():
    observer = CapabilityInstrumentor(TraceRecorder("invalid"))
    with pytest.raises(ValueError):
        observer.call(lambda: None, name="bad", capability_type="unknown")
