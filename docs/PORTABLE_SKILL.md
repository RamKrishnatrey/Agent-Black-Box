# Portable Agent Black Box skill

The portable guide lives at `skills/agent-black-box/SKILL.md`. It defines the implementation workflow and safety/privacy boundaries independently of any coding assistant.

## Supported setup adapters

| Coding assistant | Project instruction location |
|---|---|
| OpenAI Codex | `.agents/skills/agent-black-box/SKILL.md` |
| Claude Code | `.claude/skills/agent-black-box/SKILL.md` |
| Cursor | `.cursor/rules/agent-black-box.mdc` |
| GitHub Copilot | `.github/instructions/agent-black-box.instructions.md` |
| Other assistants | `AGENT_BLACK_BOX.md` portable guide; attach/reference it in project context |

Run `skills/agent-black-box/install.ps1 -Target "C:\path\to\project" -For all` from PowerShell to install all adapters into a project. Native discovery varies by assistant and version; for other products, attach the generic guide manually.

## Scope and privacy

The skill modifies the developer's own application to report explicitly observable events. It does not provide invisible access to private ChatGPT, Claude Desktop, Gemini, Copilot, or other consumer-app sessions, and cannot read hidden model reasoning. Payload capture remains disabled by default.
