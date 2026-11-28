# Weekly sync: commit everything git tracks and push it. Safe to run by hand any time.
$ErrorActionPreference = "Stop"
$root = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
Set-Location $root
$log = Join-Path $PSScriptRoot "sync.log"
function Say($msg) { $line = "$(Get-Date -Format s)  $msg"; Write-Host $line; Add-Content $log $line }

git add -A
$changed = @(git diff --cached --name-only)
if ($changed.Count -eq 0) { Say "Nothing to sync."; exit 0 }

python "Software-Factory\sync\pii_check.py"
if ($LASTEXITCODE -ne 0) { git reset -q; Say "Blocked by the PII check; nothing committed. See the list above."; exit 1 }

$areas = ($changed | ForEach-Object { ($_ -split "/")[0] } | Sort-Object -Unique) -join ", "
$msg = "Weekly sync $(Get-Date -Format yyyy-MM-dd): $($changed.Count) files ($areas)"
git commit -q -m $msg
git push -q
if ($LASTEXITCODE -ne 0) { Say "Committed but push failed: $msg"; exit 1 }
Say "Pushed: $msg"
