"""Capture a real local function call and send its trace to the local API."""

from pathlib import Path
import sys
from time import sleep

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "sdk"))

from blackbox import BlackBoxClient, TraceRecorder


def demo_search(query: str) -> dict[str, str]:
    """A local stand-in for a search tool; replace with your real tool function."""
    sleep(0.025)  # Simulate measurable tool latency.
    return {"result": f"Demo result for: {query}"}


def main() -> None:
    trace = TraceRecorder("demo research agent")
    try:
        result = trace.capture(
            "tool.called",
            name="demo_search",
            function=demo_search,
            args=("What is AI agent observability?",),
            input={"query": "What is AI agent observability?"},
            metadata={"tool_kind": "local_demo", "simulated": True},
        )
        print(f"Tool returned: {result}")
        trace.finish()
    except Exception:
        trace.finish(status="error")
        raise

    response = BlackBoxClient().send_trace(trace)
    print("Trace sent successfully:")
    print(response)


if __name__ == "__main__":
    main()
