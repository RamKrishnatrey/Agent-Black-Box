"""Demonstrate explicit skill, MCP, connector, and model telemetry.

All functions below are local stand-ins. This example makes no external API calls.
"""

from pathlib import Path
import sys
from time import sleep

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "sdk"))

from blackbox import BlackBoxClient, TraceRecorder


def retrieve_context(query: str) -> dict[str, str]:
    sleep(0.02)
    return {"context": f"Local context for: {query}"}


def call_mcp_weather(city: str) -> dict[str, str]:
    sleep(0.03)
    return {"forecast": f"Demo forecast for {city}"}


def read_workspace(project: str) -> dict[str, str]:
    sleep(0.01)
    return {"project": project, "status": "read-only demo"}


def main() -> None:
    trace = TraceRecorder("capability visibility demo")

    try:
        skill_result = trace.capture(
            "skill.invoked",
            name="context_retrieval",
            function=retrieve_context,
            args=("agent observability",),
            input={"query": "agent observability"},
            capability_type="skill",
            provider="local_demo",
        )

        mcp_result = trace.capture(
            "mcp_tool.called",
            name="weather_lookup",
            function=call_mcp_weather,
            args=("Noida",),
            input={"city": "Noida"},
            capability_type="mcp_tool",
            provider="demo_mcp_server",
            metadata={"server": "demo-weather"},
        )

        connector_result = trace.capture(
            "connector.read",
            name="workspace_reader",
            function=read_workspace,
            args=("Agent Black Box",),
            input={"project": "Agent Black Box"},
            capability_type="connector",
            provider="local_workspace",
        )

        # This is a simulated model event, not a call to a hosted model.
        trace.record(
            "model.completed",
            name="demo-chat-model",
            status="success",
            input={"prompt_summary": "Summarize the collected context"},
            output={"summary": "Three explicitly observed capabilities ran."},
            capability_type="model",
            provider="demo_provider",
            model="demo-model-v1",
            metadata={"simulated": True},
        )

        print("Skill:", skill_result)
        print("MCP tool:", mcp_result)
        print("Connector:", connector_result)
        trace.finish()
    except Exception:
        trace.finish(status="error")
        raise

    response = BlackBoxClient().send_trace(trace)
    print("\nCapability telemetry sent successfully:")
    print(response)


if __name__ == "__main__":
    main()
