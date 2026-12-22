"""Send a deliberately failing tool call to exercise failure inspection in the dashboard.

This is a controlled local demo. It does not call an external service.
"""

from pathlib import Path
import sys
from time import sleep

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "sdk"))

from blackbox import BlackBoxClient, TraceRecorder


def unavailable_tool() -> dict[str, str]:
    sleep(0.25)  # Simulate measurable time spent before the timeout.
    raise TimeoutError("Demo tool timed out after 250 ms")


def main() -> None:
    trace = TraceRecorder("failure handling demo")
    try:
        trace.capture(
            "tool.called",
            name="unavailable_tool",
            function=unavailable_tool,
            input={"tool": "unavailable_tool", "timeout_seconds": 0.25},
            metadata={"tool_kind": "local_demo", "simulated": True},
        )
    except TimeoutError:
        # The SDK has already recorded the exception details and elapsed time.
        trace.finish(status="error")

    response = BlackBoxClient().send_trace(trace)
    print("Failure trace sent successfully:")
    print(response)
    print("Open the dashboard, choose Failures, and inspect this trace.")


if __name__ == "__main__":
    main()
