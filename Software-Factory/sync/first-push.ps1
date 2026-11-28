# One-time setup: start a fresh public history for AI Foundry and push it to GitHub.
# Run from anywhere:  powershell -ExecutionPolicy Bypass -File "Software-Factory\sync\first-push.ps1"
param([string]$Remote = "https://github.com/AIDataSoftwareProduct/ai-foundry.git")
$ErrorActionPreference = "Stop"
$root = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
Set-Location $root

# Keep the old Knowledge-Factory history locally (never published), then start fresh.
if (Test-Path ".git") {
    $dest = "Knowledge-Factory\5-Archive\old-git-Knowledge-Factory-$(Get-Date -Format yyyyMMdd)"
    try {
        Move-Item ".git" $dest -ErrorAction Stop
    } catch {
        # .git can be locked by an app watching the folder (e.g. GitHub Desktop). Copy, verify, then clear in place.
        robocopy .git $dest /E /COPY:DAT /R:1 /W:1 /NFL /NDL /NJH /NJS /NP | Out-Null
        if ($LASTEXITCODE -ge 8) { throw "Could not copy .git to $dest" }
        git --git-dir="$dest" fsck --no-progress | Out-Null
        if ($LASTEXITCODE -ne 0) { throw "Archived copy at $dest failed fsck; .git left untouched." }
        Get-ChildItem .git -Force | Remove-Item -Recurse -Force
    }
    Add-Content "Knowledge-Factory\5-Archive\_move-log.csv" ".git (old Knowledge-Factory history),$dest,$(Get-Date -Format s)"
}
git init -b main | Out-Null
git config user.name "AIDataSoftwareProduct"
git config user.email "26037910+AIDataSoftwareProduct@users.noreply.github.com"   # keeps your real e-mail off public commits
git config core.autocrlf true
git remote add origin $Remote

# If GitHub already has commits (e.g. an auto-created README), build on top of them: no force push needed.
$ErrorActionPreference = "Continue"
$remoteMain = git ls-remote $Remote refs/heads/main
$ErrorActionPreference = "Stop"
if ($remoteMain) {
    git fetch -q origin main
    git reset -q --soft origin/main   # our files replace theirs; their commit stays as the parent
}

git add -A
python "Software-Factory\sync\pii_check.py"
if ($LASTEXITCODE -ne 0) { git reset -q; Write-Host "Stopped: fix the files listed above, then run this again."; exit 1 }
$count = (git diff --cached --name-only | Measure-Object).Count
git commit -q -m "AI Foundry: first public snapshot ($count files)"
git push -u origin main
Write-Host "Done. Next: run register-weekly-task.ps1 once to schedule the weekly sync."
