# register_task.ps1 — registers a Windows Scheduled Task to run run_report.bat daily at 09:00
# Run this file in an elevated PowerShell (Run as Administrator)

$taskName = "AutomateCSVReport"
$taskTime = "09:00"  # HH:mm in 24-hour format
$projectFolder = "C:\cognifyz_python_internship\automate_csv_vscode_project"
$batPath = Join-Path $projectFolder "run_report.bat"

if (-Not (Test-Path $batPath)) {
    Write-Error "run_report.bat not found at $batPath. Please create it first."
    exit 1
}

# Create the scheduled task (daily at $taskTime). If task exists, this command fails — remove existing first if needed.
$schtasksCmd = "schtasks /Create /SC DAILY /TN `"$taskName`" /TR `"$batPath`" /ST $taskTime /RL HIGHEST /F"
Write-Output "Registering scheduled task..."
Write-Output $schtasksCmd
Invoke-Expression $schtasksCmd

if ($LASTEXITCODE -eq 0) {
    Write-Output "Scheduled Task '$taskName' created to run $batPath daily at $taskTime."
} else {
    Write-Error "Failed to create scheduled task. Exit code: $LASTEXITCODE"
}
