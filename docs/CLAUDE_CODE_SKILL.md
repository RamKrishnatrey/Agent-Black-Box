# Claude Code skill

The Agent Black Box skill is an installable Claude Code skill package located at `skills/agent-black-box/SKILL.md`.

## Install into a project

Copy the `skills/agent-black-box/` directory into the target project's `.claude/skills/agent-black-box/` directory. The skill can then be invoked by asking Claude Code to use `agent-black-box`.

## What it can instrument

The skill inspects the target repository and uses the SDK integrations that match the actual code:
- OpenAI SDK calls supported by the current OpenAI adapter.
- Anthropic SDK calls supported by the current Anthropic adapter.
- Gemini SDK calls supported by the current Gemini adapter.
- Actual skill, MCP tool, connector, and custom tool functions through `CapabilityInstrumentor`.

It should instrument only calls the host application exposes. It does not provide invisible access to Claude Desktop, ChatGPT, Gemini consumer sessions, private conversations, or hidden model reasoning.

## Privacy defaults

Payload capture stays disabled. The skill should record provider/model identifiers, event names, duration, status, token usage where exposed, and safe metadata. It must not store prompts, completions, credentials, tool arguments/results, or personal data without explicit, scoped consent.

## Verification

The skill must run the project's tests, start or connect to the local Black Box backend, send a test execution, and verify that the resulting trace appears in the dashboard. If any of these steps cannot be completed, it must report that limitation instead of claiming end-to-end success.
