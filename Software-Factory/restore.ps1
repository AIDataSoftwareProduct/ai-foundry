# Rebuild a working Factory from a fresh clone of this repo.
# Safe to re-run: it only creates missing folders and syncs environments.
# Usage:  powershell -ExecutionPolicy Bypass -File .\Software-Factory\restore.ps1

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot  # the Factory root
Set-Location $root

Write-Host '1/4  Creating the empty folder skeleton'
$folders = @(
  'Knowledge-Factory\0-Inbox',
  'Knowledge-Factory\1-Projects',
  'Knowledge-Factory\2-Areas\Career',
  'Knowledge-Factory\3-Resources\Library', 'Knowledge-Factory\3-Resources\Notes', 'Knowledge-Factory\3-Resources\Media',
  'Knowledge-Factory\5-Archive',
  'Foundry\Command center\Actions', 'Foundry\Command center\Blockers', 'Foundry\Command center\Context Graph',
  'Foundry\Command center\Decisions', 'Foundry\Command center\Discovery', 'Foundry\Command center\Inbox',
  'Foundry\Command center\Knowledge', 'Foundry\Command center\Notes', 'Foundry\Command center\Projects',
  'Foundry\Command center\Runs', 'Foundry\Command center\Tags',
  'Agent-Factory\context',
  'Agent-Factory\agents\librarian\data\normalized',
  'Agent-Factory\runtimes'
)
foreach ($f in $folders) { New-Item -ItemType Directory -Force -Path (Join-Path $root $f) | Out-Null }
$moveLog = Join-Path $root 'Knowledge-Factory\5-Archive\_move-log.csv'
if (-not (Test-Path $moveLog)) { 'From,To,When' | Out-File -Encoding utf8 $moveLog }

Write-Host '2/4  Checking tools (Python 3.12+, uv)'
foreach ($cmd in 'python', 'uv') {
  if (-not (Get-Command $cmd -ErrorAction SilentlyContinue)) { throw "$cmd is not installed. See README.md." }
}

Write-Host '3/4  Syncing uv environments for every project with a pyproject.toml'
Get-ChildItem -Recurse -Filter pyproject.toml -File |
  Where-Object { $_.FullName -notmatch '\\(\.venv|node_modules|5-Archive)\\' } |
  ForEach-Object {
    Write-Host "     uv sync  $($_.DirectoryName.Substring($root.Length + 1))"
    Push-Location $_.DirectoryName
    try { uv sync } catch { Write-Warning "uv sync failed in $($_.DirectoryName): $_" }
    Pop-Location
  }

Write-Host '4/4  Regenerating agent wrappers (.claude/agents, .codex/agents)'
python (Join-Path $root 'Software-Factory\agent-tools\gen_wrappers.py')

Write-Host ''
Write-Host 'Done. Next: restore your content (see README.md, "What is not in this repo"),'
Write-Host 'then rebuild the derived indexes:'
Write-Host '  python Software-Factory/vault-tools/context_index.py refresh'
