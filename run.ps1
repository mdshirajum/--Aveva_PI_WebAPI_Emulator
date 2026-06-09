# PowerShell script to set up virtual environment and run the PI WebAPI Simulator
$ScriptDir = $PSScriptRoot
if (-not $ScriptDir) {
    $ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
}
if (-not $ScriptDir) {
    $ScriptDir = Get-Location
}

$VenvDir = Join-Path $ScriptDir "venv"
$ReqFile = Join-Path $ScriptDir "requirements.txt"
$AppFile = Join-Path $ScriptDir "app.py"
$PythonExe = Join-Path $VenvDir "Scripts\python.exe"
$PipExe = Join-Path $VenvDir "Scripts\pip.exe"

# Check if Python is installed
try {
    $pythonVersion = python --version 2>&1
    Write-Host "Found Python: $pythonVersion" -ForegroundColor Gray
} catch {
    Write-Error "Python is not installed or not in system PATH. Please install Python."
    Exit 1
}

# Create virtual environment if it doesn't exist
if (-not (Test-Path $VenvDir)) {
    Write-Host "Creating Python virtual environment in $VenvDir..." -ForegroundColor Cyan
    python -m venv $VenvDir
}

# Install requirements
Write-Host "Installing requirements from requirements.txt..." -ForegroundColor Cyan
& $PythonExe -m pip install --upgrade pip
& $PipExe install -r $ReqFile

# Start the simulator
Write-Host "Starting PI WebAPI Simulator on http://localhost:5000..." -ForegroundColor Green
Write-Host "Press Ctrl+C to stop." -ForegroundColor Yellow
& $PythonExe $AppFile
