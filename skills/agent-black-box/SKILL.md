---
name: agent-black-box
description: Add, configure, debug, or verify privacy-first Agent Black Box observability in the current codebase. Use for instrumenting AI model calls, agent runs, tools, skills, MCP tools, connectors, latency, errors, and traces.
---

# Agent Black Box — Portable Agent Skill

You are helping the developer instrument **their own application code** with Agent Black Box. Follow this guide regardless of which coding assistant or IDE hosts you.

## Mission

Make observable agent execution visible in the developer's local Agent Black Box dashboard:
- logical agent runs and nested steps where the SDK supports them;
- provider/model calls (only supported endpoints and modes);
- actual skill, MCP tool, connector, and custom tool invocations;
- success/failure, duration, retries, and token usage when available;
- safe, useful metadata.

## Hard boundaries

- This is a coding workflow, not a background monitor.
- Do not claim to see private ChatGPT, Claude, Gemini, Copilot, or other consumer-app conversations or hidden reasoning.
- Instrument only the developer's own code and runtime interfaces that are explicitly exposed.
- Never capture prompts, completions, tool arguments/results, secrets, API keys, personal data, or file contents by default.
- Never put credentials in source code, trace metadata, logs, or commits.
- Do not change providers or route traffic through the Black Box gateway unless explicitly requested.
- Preserve application behavior. Record errors and re-raise them.
- If telemetry delivery fails, do not silently convert a successful business operation into a failure; explain and handle telemetry errors separately.
- Do not invent token counts, cost, quality scores, parent-child relationships, or adapter coverage.

## Required workflow

1. Inspect the repository, entry points, provider SDKs, agent loop, tool/skill registry, MCP integration, async paths, tests, package manager, and existing telemetry.
2. Explain a concise implementation plan before broad edits. Preserve existing behavior and credentials.
3. Read the actual SDK source and tests in the installed Agent Black Box version. Do not assume a method or provider endpoint exists.
4. Use the least invasive integration:
   - OpenAI: `blackbox.integrations.OpenAIInstrumentor` where its supported API matches.
   - Anthropic: `blackbox.integrations.AnthropicInstrumentor` where its supported API matches.
   - Gemini: `blackbox.integrations.GeminiInstrumentor` where its supported API matches.
   - Skills/tools/MCP/connectors: `blackbox.integrations.CapabilityInstrumentor`.
   - Other providers/frameworks: explicit custom instrumentation using the SDK's public TraceRecorder API; otherwise document the unsupported surface.
5. Create one trace per logical agent run. Attach model and capability events to that run where the SDK supports it.
6. Instrument actual execution functions, not only tool descriptions or registration metadata.
7. Keep payload capture disabled. Prefer provider/model IDs, capability names/types, status, duration, retry counts, and usage counters.
8. Add tests for success, exceptions, async behavior where relevant, and payload redaction.
9. Run the relevant tests. If the local backend is available at `BLACKBOX_API_URL` (default `http://127.0.0.1:8000`), send a safe test trace and verify it in the dashboard.
10. Report exactly what is instrumented, what is not visible, privacy defaults, tests, and run commands.

## SDK guidance

The repository currently contains the SDK under `sdk/`. Use the repository's documented installation method. Do not invent a PyPI package/version or assume this SDK is already published.

Capability instrumentation concept (confirm exact signature in the checked-out SDK before use):

```python
from blackbox.integrations import CapabilityInstrumentor

observe = CapabilityInstrumentor(trace)  # payload capture should remain off
result = observe.call(
    actual_tool_function,
    name="knowledge.search",
    capability_type="tool",  # skill, mcp_tool, connector, or tool
    provider="internal-search",
    kwargs={"query": query},
)
```

For async functions use the SDK's supported async wrapper. Check the actual `TraceRecorder.finish`, client send method, and provider adapter signatures before writing lifecycle code.

## Completion report

- Agent run boundaries instrumented.
- Providers, endpoints, and streaming modes instrumented (be precise).
- Skills, MCP tools, connectors, and custom tools instrumented.
- Errors, durations, token usage and retries captured where available.
- Payload capture state and redaction behavior.
- Tests executed and results.
- Exact local verification steps.
- Known blind spots and unsupported APIs.
