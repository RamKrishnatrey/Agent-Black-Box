# Provider and capability integrations

Provider adapters wrap explicit API calls made by your application. They do not inspect unrelated ChatGPT, Claude, or Gemini consumer-app sessions.

## OpenAI, Claude, and Gemini

See the provider examples and adapter classes in `sdk/blackbox/integrations/`. Install only the provider SDK you use. Provider credentials remain with the provider client; Black Box does not need your API key. Prompt/response content is excluded by default.

## Skills, MCP tools, connectors, and tools

Use `CapabilityInstrumentor` to wrap the actual function your agent invokes:

```python
from blackbox import TraceRecorder, BlackBoxClient
from blackbox.integrations import CapabilityInstrumentor

trace = TraceRecorder("research agent")
observe = CapabilityInstrumentor(trace)
result = observe.call(
    my_mcp_client.call_tool,
    name="browser.search",
    capability_type="mcp_tool",
    provider="browser-mcp",
    kwargs={"name": "search", "arguments": {"query": "docs"}},
)
trace.finish()
BlackBoxClient().send_trace(trace)
```

For async functions, use `await observe.call_async(...)`. Supported capability types are `skill`, `mcp_tool`, `connector`, and `tool`. By default, argument values and result contents are not stored; only argument count/names and result type are recorded. Enable `capture_payloads=True` only when the payloads are safe to store.

This is explicit instrumentation: the host application must wrap the actual execution. The helper does not automatically discover or intercept every MCP server or skill in a process.

## Gateway roadmap

A local gateway is planned for model requests deliberately routed through it. A safe gateway needs streaming support, provider-specific protocol handling, local credential storage, redaction, request-size limits, and access controls before it can be considered production-ready.
