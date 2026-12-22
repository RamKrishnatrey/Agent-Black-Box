"""Record a demo agent run and send it to a local Agent Black Box backend."""

from pathlib import Path
import sys
from time import perf_counter

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "sdk"))

from blackbox import BlackBoxClient, TraceRecorder


def main() -> None:
    trace = TraceRecorder("demo research agent")
    started = perf_counter()

    # This is a simulated tool call. Replace it with your application's real
    # tool invocation and explicitly record the observable input/output.
    query = "What is AI agent observability?"
    result = "Observability records events, tool calls, errors, and timings."

    trace.record(
        "tool.called",
        name="demo_search",
        input={"query": query},
        output={"result": result},
        duration_ms=(perf_counter() - started) * 1000,
        metadata={"tool_kind": "simulated"},
    )
    trace.finish()

    client = BlackBoxClient()
    response = client.send_trace(trace)
    print("Trace sent successfully:")
    print(response)


if __name__ == "__main__":
    main()
