"""Demonstrate near-live trace updates using local snapshots."""
from __future__ import annotations
from pathlib import Path
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "sdk"))
from blackbox import BlackBoxClient, TraceRecorder

def main() -> None:
    trace = TraceRecorder("Live Observer demonstration")
    client = BlackBoxClient()
    client.send_snapshot(trace)
    print("Trace is now visible as running. Watch the dashboard update.")

    steps = [
        ("skill.invoked", "planner_skill", "skill", "local-agent"),
        ("model.request", "claude-sonnet-demo", "model", "anthropic"),
        ("mcp.tool.called", "filesystem.read_file", "mcp_tool", "local-mcp"),
        ("tool.called", "summarize_result", "tool", "demo-agent"),
    ]
    for event_type, name, capability, provider in steps:
        time.sleep(2)
        trace.record(event_type, name=name, status="success",
                     input={"demo": True}, output={"completed": True},
                     duration_ms=120.0, capability_type=capability, provider=provider)
        client.send_snapshot(trace)
        print(f"Updated snapshot: {name}")

    trace.finish()
    client.send_snapshot(trace)
    print(f"Finished trace: {trace.trace_id}")

if __name__ == "__main__":
    main()
