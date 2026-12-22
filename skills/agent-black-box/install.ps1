param(
  [Parameter(Mandatory=$true)][string]$Target,
  [ValidateSet("all","codex","claude","cursor","copilot","generic")][string]$For = "all"
)
$ErrorActionPreference = "Stop"
$source = Split-Path -Parent $MyInvocation.MyCommand.Path
$targetPath = (Resolve-Path -LiteralPath $Target).Path
$core = Join-Path $source "SKILL.md"
function Install-Guide($destination, $filename = "SKILL.md") {
  $to = Join-Path $targetPath $destination
  New-Item -ItemType Directory -Force -Path $to | Out-Null
  Copy-Item -LiteralPath $core -Destination (Join-Path $to $filename) -Force
  Write-Host "Installed: $destination/$filename"
}
if ($For -in @("all","codex")) { Install-Guide ".agents/skills/agent-black-box" }
if ($For -in @("all","claude")) { Install-Guide ".claude/skills/agent-black-box" }
if ($For -in @("all","cursor")) {
  $to = Join-Path $targetPath ".cursor/rules"
  New-Item -ItemType Directory -Force -Path $to | Out-Null
  $body = Get-Content -Raw -LiteralPath $core
  $header = "---" + [Environment]::NewLine + "description: Agent Black Box observability workflow" + [Environment]::NewLine + "alwaysApply: false" + [Environment]::NewLine + "---" + [Environment]::NewLine
  Set-Content -LiteralPath (Join-Path $to "agent-black-box.mdc") -Value ($header + $body) -Encoding UTF8
  Write-Host "Installed: .cursor/rules/agent-black-box.mdc"
}
if ($For -in @("all","copilot")) {
  $to = Join-Path $targetPath ".github/instructions"
  New-Item -ItemType Directory -Force -Path $to | Out-Null
  $body = Get-Content -Raw -LiteralPath $core
  $header = "---" + [Environment]::NewLine + "applyTo: **" + [Environment]::NewLine + "---" + [Environment]::NewLine
  Set-Content -LiteralPath (Join-Path $to "agent-black-box.instructions.md") -Value ($header + $body) -Encoding UTF8
  Write-Host "Installed: .github/instructions/agent-black-box.instructions.md"
}
if ($For -in @("all","generic")) { Copy-Item -LiteralPath $core -Destination (Join-Path $targetPath "AGENT_BLACK_BOX.md") -Force }
$scanner = Join-Path $source "scripts/inspect_project.py"
if (Test-Path $scanner) {
  $scripts = Join-Path $targetPath ".agent-black-box"
  New-Item -ItemType Directory -Force -Path $scripts | Out-Null
  Copy-Item -LiteralPath $scanner -Destination (Join-Path $scripts "inspect_project.py") -Force
  Write-Host "Installed: .agent-black-box/inspect_project.py"
}
Write-Host "Done. Reload the coding assistant if it caches project instructions."