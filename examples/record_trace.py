"""Run this file to create a local JSON trace without external APIs."""

import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "sdk"))

from blackbox import TraceRecorder


def main() -> None:
    trace = TraceRecorder("example research workflow")
    trace.record(
        "tool.called",
        name="demo_search",
        input={"query": "What is agent observability?"},
        output={"results": ["Trace events make executions inspectable."]},
        duration_ms=8.4,
        metadata={"tool_kind": "demo"},
    )
    trace.record(
        "step.completed",
        name="draft summary",
        output={"summary": "Observable events help debug agent workflows."},
    )
    trace.finish()

    destination = Path("sample-trace.json")
    destination.write_text(json.dumps(trace.to_dict(), indent=2), encoding="utf-8")
    print(f"Saved trace to {destination.resolve()}")


if __name__ == "__main__":
    main()
