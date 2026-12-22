param(
  [Parameter(Mandatory=$true)]
  [string]$Target,
  [ValidateSet("all","codex","claude","cursor","copilot","generic")]
  [string]$For = "all"
)
$ErrorActionPreference = "Stop"
$source = Split-Path -Parent $MyInvocation.MyCommand.Path
$targetPath = (Resolve-Path -LiteralPath $Target).Path
function Copy-Skill($relative, $destination) {
  $from = Join-Path $source $relative
  $to = Join-Path $targetPath $destination
  New-Item -ItemType Directory -Force -Path $to | Out-Null
  Copy-Item -Path (Join-Path $from "*") -Destination $to -Recurse -Force
  Write-Host "Installed: $destination"
}
if ($For -in @("all","codex")) { Copy-Skill "adapters/codex" ".agents/skills/agent-black-box" }
if ($For -in @("all","claude")) { Copy-Skill "adapters/claude" ".claude/skills/agent-black-box" }
if ($For -in @("all","cursor")) { Copy-Skill "adapters/cursor" ".cursor/rules" }
if ($For -in @("all","copilot")) { Copy-Skill "adapters/copilot" ".github/instructions" }
if ($For -in @("all","generic")) {
  $guide = Join-Path $source "SKILL.md"
  Copy-Item $guide (Join-Path $targetPath "AGENT_BLACK_BOX.md") -Force
  Write-Host "Installed: AGENT_BLACK_BOX.md (portable guide; attach or reference it in any assistant)"
}
Write-Host "Agent Black Box instructions installed. Restart or reload your coding assistant if it caches project instructions."
