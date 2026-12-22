"""Instrument real skill/MCP/connector functions without changing their behavior."""
from pathlib import Path
import sys
from time import sleep
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "sdk"))
from blackbox import BlackBoxClient, TraceRecorder
from blackbox.integrations import CapabilityInstrumentor

def fake_mcp_search(query: str) -> dict:
    sleep(0.15)
    return {"matches": 4, "query": query}

def main() -> None:
    trace = TraceRecorder("agent with capabilities")
    observe = CapabilityInstrumentor(trace)
    observe.call(fake_mcp_search, name="browser.search", capability_type="mcp_tool",
                 provider="browser-mcp", kwargs={"query": "public documentation"})
    observe.call(lambda: "summary ready", name="research_skill",
                 capability_type="skill", provider="agent-runtime")
    trace.finish()
    print(BlackBoxClient().send_trace(trace))

if __name__ == "__main__":
    main()
