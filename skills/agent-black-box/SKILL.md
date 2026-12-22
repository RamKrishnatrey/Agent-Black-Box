---
name: agent-black-box
description: Instrument an AI agent project with Agent Black Box so model calls, tools, skills, MCP tools, connectors, latency, errors, and trace metadata appear in its local observability dashboard. Use when a developer asks to add, configure, debug, or verify Agent Black Box observability in a codebase.
---

# Agent Black Box — Agent Instrumentation Skill

Use this skill to add **explicit, privacy-first observability** to the current project.

## What this skill does

- Detects the project's language, agent framework, model provider, and tool execution points.
- Adds the Agent Black Box Python SDK or documents the equivalent integration point.
- Instruments model calls using the supported OpenAI, Anthropic, or Gemini adapter when the code uses that provider.
- Instruments actual skill, MCP tool, connector, and custom tool execution using `CapabilityInstrumentor`.
- Groups related model/tool events under a trace where the host application exposes a natural execution boundary.
- Verifies that traces reach the developer's local Black Box API.

## Important boundary

A skill is an instruction package, **not a background monitor or runtime hook**. Installing this skill does not grant access to private ChatGPT, Claude Desktop, Gemini, or other app sessions. It can modify the user's own agent application so that the application explicitly reports supported events to Black Box.

Never claim to observe hidden model reasoning, private consumer-app conversations, or activity that the host runtime does not expose. Record only observable events and metadata.

## Workflow

1. Inspect the repository before editing. Identify the entry point, provider SDK, agent loop, tool registry, async boundaries, tests, dependency manager, and existing telemetry.
2. Ask before making broad or destructive changes. Preserve existing behavior and provider credentials.
3. Prefer the smallest integration that fits the real architecture:
   - OpenAI SDK: `blackbox.integrations.OpenAIInstrumentor`.
   - Anthropic SDK: `blackbox.integrations.AnthropicInstrumentor`.
   - Gemini SDK: `blackbox.integrations.GeminiInstrumentor`.
   - Skills, MCP tools, connectors, and custom tools: `blackbox.integrations.CapabilityInstrumentor`.
4. Do not route provider traffic through the Black Box gateway unless the developer explicitly chooses gateway routing. SDK instrumentation is often less invasive.
5. Create one `TraceRecorder` per logical agent run. Instrument model calls and each actual capability invocation on that trace. Finish and send the trace even when the run fails, using `try/finally` or equivalent.
6. Keep payload capture disabled by default. Do not record prompts, completions, tool arguments, tool results, secrets, API keys, personal data, or file contents unless the developer explicitly opts in for a specific safe field. Prefer allowlisted metadata and counts.
7. Preserve exception behavior: record the failure, then re-raise it. Telemetry transport failures should not silently alter the agent's business result; handle them separately and explain the tradeoff.
8. Add or update tests for successful calls, failures, async calls where relevant, and payload redaction.
9. Verify the local API is reachable at `http://127.0.0.1:8000` (or the configured `BLACKBOX_API_URL`). Run the project's tests and a minimal instrumented example.
10. Summarize changed files, event coverage, privacy behavior, limitations, and exact run commands.

## SDK usage patterns

The SDK lives in this repository under `sdk/`. For a local checkout, install it in editable mode from the repository root if packaging is configured; otherwise use the repository's documented SDK import path and setup. Do not invent a published package version.

### Trace lifecycle

```python
from blackbox import BlackBoxClient, TraceRecorder

trace = TraceRecorder("customer-support-agent")
try:
    # Run the existing agent workflow here.
    pass
except Exception as exc:
    trace.finish(error=exc)
    raise
else:
    trace.finish()
finally:
    BlackBoxClient().send_trace(trace)
```

Check the actual `TraceRecorder.finish` signature before copying this pattern; adapt to the SDK version in the checked-out repository. Ensure sending the trace does not mask the original exception.

### Capability instrumentation

```python
from blackbox.integrations import CapabilityInstrumentor

observe = CapabilityInstrumentor(trace)  # capture_payloads defaults to False
result = observe.call(
    search_documents,
    name="knowledge.search",
    capability_type="tool",  # use "skill", "mcp_tool", or "connector" when accurate
    provider="internal-search",
    kwargs={"query": query},
)
```

For async capabilities use `await observe.call_async(...)`. Wrap the actual function that executes the capability, not merely its declaration or description.

### Provider instrumentation

Read the exact adapter source and tests before editing. Adapters may wrap specific API methods and may not cover every endpoint, streaming mode, or framework. Do not imply universal coverage. Keep provider API keys in the provider's normal environment/configuration; never pass them as trace metadata.

## Trace design

Use stable, descriptive names. Add safe metadata such as:
- provider and model identifier;
- capability type and capability name;
- agent/workflow name and non-sensitive version;
- status, duration, retry count, and token usage when the provider exposes it;
- correlation/parent identifiers only when supported by the SDK.

Do not fabricate token counts, quality scores, cost, or nested parent-child relationships. Distinguish a stored trace from replaying a model/tool call.

## Local verification

- Start the Black Box backend using the repository's documented command.
- Run the instrumented agent once.
- Confirm the trace appears in the dashboard and inspect provider/model/capability labels.
- Confirm prompt/response and tool payloads are absent when payload capture is disabled.
- Run the full existing test suite and frontend build if frontend files changed.

If the local backend is unavailable, explain that instrumentation code was added but end-to-end delivery has not been verified.

## Completion report

Report:
1. Which model calls and capabilities are instrumented.
2. Which activity remains invisible and why.
3. Whether payload capture is off (default) or explicitly enabled.
4. Tests run and their results.
5. How to start the local dashboard and execute the instrumented agent.
