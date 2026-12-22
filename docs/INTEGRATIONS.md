# Provider integrations

## The important distinction: API key vs. observing an agent

Adding an OpenAI, Anthropic, or Gemini API key to Black Box does **not** grant access to all activity in ChatGPT, Claude, Gemini, or other apps. Provider API keys authorize API requests made by software that uses that key. They do not grant access to unrelated browser sessions, chat histories, or work performed in other products.

The supported approach is explicit instrumentation:

1. Your agent makes a provider API call through its normal SDK.
2. A Black Box adapter wraps that call and records safe telemetry.
3. The trace is sent to your local Black Box backend.
4. The dashboard shows the model/provider, timing, outcome, and available usage metrics.

For a future easy-onboarding experience, Black Box can provide a local gateway/proxy. Users would configure their provider key locally and route their agent's API base URL through that gateway. Only requests routed through it can be observed. This does not automatically capture work in unrelated consumer apps.

## OpenAI Chat Completions (available)

Install the optional OpenAI SDK:

```powershell
py -m pip install openai
$env:OPENAI_API_KEY = "your-key"
py examples/openai_chat_completion.py
```

Keep the Black Box API running. The example uses the official OpenAI Python client and wraps its Chat Completions call with `OpenAIInstrumentor`.

The provider key stays in the local Python process and is not included in trace data. By default, prompt and generated text are not stored. The event records:
- Provider and model identity
- Request message count and streaming flag
- Call duration
- Finish reason and choice count
- Prompt, completion, and total token counts when returned by the provider
- Error type/message if the provider call fails

To explicitly store prompt/response content, an application can construct the instrumentor with `capture_content=True`. Do this only when appropriate for the data being processed. Never commit API keys to source control.

## Current scope

- OpenAI Chat Completions: implemented as an optional Python SDK adapter.
- OpenAI Responses API: not yet implemented by this adapter.
- Anthropic Claude: planned.
- Google Gemini: planned.
- Automatic visibility into ChatGPT/Claude/Gemini consumer app sessions: not supported.
- Local gateway/proxy: planned, and would observe only traffic deliberately routed through it.

The current local API is for development and has no production-grade authentication. Do not expose it to the public internet.
