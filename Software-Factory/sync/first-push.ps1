# One-time setup: start a fresh public history for AI Foundry and push it to GitHub.
# Run from anywhere:  powershell -ExecutionPolicy Bypass -File "Software-Factory\sync\first-push.ps1"
param([string]$Remote = "https://github.com/AIDataSoftwareProduct/ai-foundry.git")
$ErrorActionPreference = "Stop"
$root = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
Set-Location $root

# Keep the old Knowledge-Factory history locally (never published), then start fresh.
if (Test-Path ".git") {
    $dest = "Knowledge-Factory\5-Archive\old-git-Knowledge-Factory-20261128"
    Move-Item ".git" $dest
    Add-Content "Knowledge-Factory\5-Archive\_move-log.csv" ".git (old Knowledge-Factory history),$dest,$(Get-Date -Format s)"
}
git init -b main | Out-Null
git config user.name "AIDataSoftwareProduct"
git config user.email "26037910+AIDataSoftwareProduct@users.noreply.github.com"   # keeps your real e-mail off public commits
git config core.autocrlf true
git remote add origin $Remote

git add -A
python "Software-Factory\sync\pii_check.py"
if ($LASTEXITCODE -ne 0) { git reset -q; Write-Host "Stopped: fix the files listed above, then run this again."; exit 1 }
$count = (git diff --cached --name-only | Measure-Object).Count
git commit -q -m "AI Foundry: first public snapshot ($count files)"
git push -u origin main
Write-Host "Done. Next: run register-weekly-task.ps1 once to schedule the weekly sync."
