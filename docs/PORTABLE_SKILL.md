# Portable Agent Black Box skill

The shared guide is `skills/agent-black-box/SKILL.md`. Platform adapters install that guide locally.

| Coding assistant | Project instruction location |
|---|---|
| OpenAI Codex | `.agents/skills/agent-black-box/SKILL.md` |
| Claude Code | `.claude/skills/agent-black-box/SKILL.md` |
| Cursor | `.cursor/rules/agent-black-box.mdc` |
| GitHub Copilot | `.github/instructions/agent-black-box.instructions.md` |
| Other assistants | `AGENT_BLACK_BOX.md` as project context |

Install from PowerShell: `skills/agent-black-box/install.ps1 -Target "C:\path\to\project" -For all`.

The installer also copies a read-only scanner to `.agent-black-box/inspect_project.py`. It detects likely provider/framework markers from source and dependency manifests; it does not read .env files, credentials, or runtime payloads. Detection is advisory; the assistant must inspect actual call sites before editing.

The skill guides the assistant to select a supported SDK adapter, add safe instrumentation and focused tests, then verify trace delivery if the local backend is available. It must report any step it could not complete and must not claim tests or verification without running them.

The skill modifies the developer's own application code. It does not monitor private consumer-app sessions or hidden model reasoning. Payload capture stays disabled by default.