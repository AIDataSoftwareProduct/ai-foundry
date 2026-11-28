# Schedule weekly-sync.ps1 every Sunday at 20:00 (runs while you're signed in to Windows).
$script = Join-Path $PSScriptRoot "weekly-sync.ps1"
$action = New-ScheduledTaskAction -Execute "powershell.exe" -Argument "-NoProfile -ExecutionPolicy Bypass -File `"$script`""
$trigger = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Sunday -At 8pm
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable
Register-ScheduledTask -TaskName "AI Foundry weekly sync" -Action $action -Trigger $trigger -Settings $settings -Force | Out-Null
Write-Host "Scheduled: AI Foundry weekly sync, Sundays 20:00. Missed runs start at next sign-in."
