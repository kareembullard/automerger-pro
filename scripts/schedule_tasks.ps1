# AutoMerger Pro Task Scheduler Script

# Check if running with administrative privileges
$isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $isAdmin) {
    Write-Error "This script requires administrative privileges. Please run as administrator."
    exit 1
}

# Configuration
$scriptPath = Split-Path -Parent $MyInvocation.MyCommand.Path
$venvPath = Join-Path $scriptPath "..\venv"
$pythonPath = Join-Path $venvPath "Scripts\python.exe"
$appPath = Join-Path $scriptPath "..\src\workflows.py"

# Create scheduled tasks
$taskName = "AutoMerger_Daily"
$trigger = New-ScheduledTaskTrigger -Daily -At 6PM
$action = New-ScheduledTaskAction -Execute $pythonPath -Argument $appPath
$principal = New-ScheduledTaskPrincipal -UserId "SYSTEM" -LogonType ServiceAccount -RunLevel Highest

try {
    Register-ScheduledTask -TaskName $taskName -Trigger $trigger -Action $action -Principal $principal -Description "AutoMerger Pro daily merge task" -Force
    Write-Host "Successfully created scheduled task: $taskName"
} catch {
    Write-Error "Failed to create scheduled task: $_"
    exit 1
}

# Set up weekly backup task
$backupTaskName = "AutoMerger_Weekly_Backup"
$backupTrigger = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Sunday -At 12AM
$backupAction = New-ScheduledTaskAction -Execute $pythonPath -Argument "$appPath --backup"

try {
    Register-ScheduledTask -TaskName $backupTaskName -Trigger $backupTrigger -Action $backupAction -Principal $principal -Description "AutoMerger Pro weekly backup task" -Force
    Write-Host "Successfully created scheduled task: $backupTaskName"
} catch {
    Write-Error "Failed to create backup task: $_"
    exit 1
}

Write-Host "Task scheduling complete. Use Task Scheduler to view or modify tasks."