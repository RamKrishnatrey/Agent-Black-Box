# Product Vision: Agent Black Box

## The product

Agent Black Box is both a self-hosted local application and a developer observability toolkit. A person should be able to download and run the application to inspect AI systems they explicitly connect, while a developer should be able to instrument a custom agent with a small SDK.

The product is not a universal background spy. It cannot automatically see arbitrary ChatGPT/Claude browser sessions or private provider internals. Data enters through explicit SDK instrumentation, supported provider adapters, MCP integrations, or user-configured gateways.

## Three pillars

### 1. Observer
- Unified run history across connected agents and providers.
- Trace timelines with model calls, tool calls, retries, errors, and durations.
- Inspectable input/output payloads with configurable capture and redaction.
- Filters by provider, model, agent, status, and time.

### 2. Analyzer
- Latency distributions and trends.
- Success/failure rates and error categories.
- Token counts and estimated cost when provider usage data is available.
- Tool usage and bottleneck analysis.
- Skill, MCP server/tool, and connector usage visibility: names/IDs, invocation counts, duration, outcomes, and associated agent runs.
- Clear distinction between measured, provider-reported, and estimated metrics.

### 3. Integration and capability visibility

Show which external capabilities an instrumented agent actually uses:
- Skills invoked (where the host/integration exposes skill identity).
- MCP servers and individual MCP tools invoked.
- Connectors or integrations used (for example, a provider/API connector).
- Invocation count, duration, success/failure, retries, and the trace/run that triggered each call.
- Optional input/output summaries subject to user-configured capture and redaction.

Represent these as normalized events with a capability type such as `skill`, `mcp_tool`, `connector`, or `tool`, plus a stable name/ID and provider/server metadata where available. Do not imply that Black Box can see hidden or uninstrumented activity: each host or agent must explicitly expose or emit these events.

### 4. Comparator
- Compare two agents/models on the same task or evaluation set.
- Compare versions of one agent over time.
- Side-by-side latency, token usage, cost, tool calls, failures, and evaluator scores.
- Do not declare a universal "best model"; show task-specific measurements and trade-offs.
- Quality scoring must come from explicit evaluation methods (rubrics, deterministic checks, or human ratings), not invented model scores.

## User experiences

### Local application
1. Download/clone and install.
2. Start the local service and dashboard.
3. Connect an integration or instrument a custom agent.
4. Inspect activity and analytics locally.
5. Export or delete data under user control.

### Developer SDK
1. Install the SDK.
2. Add a recorder/client to an agent.
3. Set provider/model/agent metadata.
4. Emit model and tool lifecycle events, usage, and errors.
5. View those traces in the same local dashboard.

## Integration strategy

Build a provider-neutral event schema first. Then implement adapters incrementally:
- Generic Python agent instrumentation (first).
- OpenAI API integration.
- Anthropic API integration.
- Google Gemini integration.
- MCP server/tool instrumentation and usage visibility.
- Skill and connector invocation events where supported by the host platform.
- Other providers and frameworks based on demand.

GPT and Claude assistant integrations should be treated as explicit connectors/actions that can query or submit authorized telemetry. A custom GPT or Claude integration cannot automatically inspect all of its host application's activity.

## Architecture direction

- Python SDK and provider adapters.
- FastAPI ingestion/query API.
- Local SQLite for the initial single-user installation; evaluate a more scalable store later.
- React dashboard.
- Optional MCP server exposing safe, read-only tools such as list traces, get trace details, and summarize analytics.
- Local-first by default. Any remote/hosted mode requires authentication, authorization, encryption, redaction, retention controls, and clear consent.

## Non-goals and trust boundaries

- No hidden chain-of-thought capture.
- No silent browser/session surveillance.
- No claims of automatic monitoring without an installed/configured integration.
- No fabricated cost, token, latency, or quality values.
- Replaying a stored trace is not the same as rerunning the original model/tool calls.

## Delivery milestones

1. **Foundation hardening:** stable event schema, API validation, integration tests, SDK docs.
2. **Generic agent instrumentation:** ergonomic decorators/context managers and provider/model metadata.
3. **Local app packaging:** one-command startup, setup wizard, health checks, data location and deletion controls.
4. **Provider adapters:** OpenAI, Anthropic, then Gemini; capture reported usage and timing.
5. **MCP integration:** expose read-only observability tools to compatible assistants and clients.
6. **Comparison workspace:** paired runs, task sets, side-by-side metrics, optional quality evaluations.
7. **Distribution readiness:** authentication for remote use, redaction, retention, security review, installers and documentation.

## Immediate next engineering task

Define and test the provider-neutral event schema. It should represent agent identity, provider, model, operation type, capability type (skill/MCP tool/connector/general tool), capability name/ID, timestamps, duration, status, token usage, cost metadata, and safely captured payloads without requiring any one provider.
