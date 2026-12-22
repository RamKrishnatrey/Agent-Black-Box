---
name: agent-black-box
description: Add, configure, debug, or verify privacy-first Agent Black Box observability in the current codebase. Use for instrumenting AI model calls, agent runs, tools, skills, MCP tools, connectors, latency, errors, and traces.
---

# Agent Black Box — Portable Agent Skill

You are helping instrument the developer's own application code. This guide is the source of truth regardless of which coding assistant or IDE hosts you.

## Mission

Make observable agent execution visible in the developer's local Agent Black Box dashboard: logical agent runs; provider/model calls; actual skill, MCP tool, connector, and custom tool invocations; success/failure, duration, retries, and token usage where available.

## Hard boundaries

- This is a coding workflow, not a background monitor.
- Do not claim to see private ChatGPT, Claude, Gemini, Copilot, or other consumer-app conversations or hidden reasoning.
- Instrument only the developer's own code and runtime interfaces that are explicitly exposed.
- Never capture prompts, completions, tool arguments/results, secrets, API keys, personal data, or file contents by default.
- Never put credentials in source code, trace metadata, logs, or commits.
- Do not change providers or route traffic through the Black Box gateway unless explicitly requested.
- Preserve application behavior. Record errors and re-raise them.
- Telemetry delivery failure must not silently convert a successful business operation into a failure; handle telemetry errors separately.
- Do not invent token counts, cost, quality scores, parent-child relationships, or adapter coverage.

## Automatic workflow

1. Run the bundled read-only scanner: `python .agent-black-box/inspect_project.py .` from the target project root. If unavailable, inspect manifests and imports manually. It reads filenames and provider/framework markers only; it does not read .env files or runtime payloads.
2. Inspect actual agent entry points, model call sites, tool registry, skill/MCP handlers, async paths, tests, package manager, and existing telemetry. Scanner detections are hints, not proof.
3. Produce a short coverage plan identifying exact files/functions to instrument and unsupported endpoints/modes. Avoid broad rewrites.
4. Select the least invasive adapter:
   - OpenAI: `blackbox.integrations.OpenAIInstrumentor` for supported Chat Completions.
   - Anthropic: `blackbox.integrations.AnthropicInstrumentor` for supported Messages.
   - Gemini: `blackbox.integrations.GeminiInstrumentor` for supported generate-content.
   - Skills/tools/MCP/connectors: `blackbox.integrations.CapabilityInstrumentor`.
   - Other providers/frameworks: explicit custom instrumentation using public TraceRecorder APIs, or report unsupported.
5. Install the SDK from the checked-out Agent Black Box repository using its actual packaging/dependency layout. Do not invent a published PyPI package/version. If not packaged, use a documented editable/local path or ask before copying SDK code.
6. Create one trace per logical agent run. Attach model and capability events to that run where supported. Instrument actual execution functions, not declarations alone.
7. Keep payload capture disabled. Prefer provider/model IDs, capability names/types, status, duration, retry counts, and usage counters.
8. Add focused tests for success, exceptions, async behavior where relevant, and payload redaction. Preserve existing tests and dependencies.
9. Run relevant tests and checks. If the local backend is available at `BLACKBOX_API_URL` (default `http://127.0.0.1:8000`), send a safe test trace and verify it in the dashboard. Do not claim verification if not run.
10. Summarize exact event coverage, files changed, privacy behavior, tests, run commands, and blind spots.

## SDK guidance

Read the actual adapter and tests in the checked-out SDK before use. Confirm method signatures and provider endpoint support; streaming may not be supported.

Capability instrumentation concept (verify signature before use):

```python
from blackbox.integrations import CapabilityInstrumentor
observe = CapabilityInstrumentor(trace)  # capture_payloads defaults to False
result = observe.call(
    actual_tool_function,
    name="knowledge.search",
    capability_type="tool",  # skill, mcp_tool, connector, or tool
    provider="internal-search",
    kwargs={"query": query},
)
```

For async functions use the SDK's supported async wrapper. Check actual TraceRecorder.finish and BlackBoxClient send methods before writing lifecycle code.

## Completion report

- Agent run boundaries and files instrumented.
- Providers, endpoints, and streaming modes instrumented.
- Skills, MCP tools, connectors, and custom tools instrumented.
- Errors, durations, token usage, retries captured where available.
- Payload capture state and redaction behavior.
- Tests executed and results.
- Exact local verification steps.
- Known blind spots and unsupported APIs.