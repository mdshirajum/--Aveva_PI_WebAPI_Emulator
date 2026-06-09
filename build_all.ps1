# PowerShell script to install dependencies and compile the documentation and presentation
$ScriptDir = $PSScriptRoot
if (-not $ScriptDir) {
    $ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
}
if (-not $ScriptDir) {
    $ScriptDir = Get-Location
}

$VenvDir = Join-Path $ScriptDir "venv"
$ReqFile = Join-Path $ScriptDir "requirements.txt"
$DocScript = Join-Path $ScriptDir "generate_docs.py"
$PythonExe = Join-Path $VenvDir "Scripts\python.exe"
$PipExe = Join-Path $VenvDir "Scripts\pip.exe"

# Create virtual environment if it doesn't exist
if (-not (Test-Path $VenvDir)) {
    Write-Host "Creating Python virtual environment in $VenvDir..." -ForegroundColor Cyan
    python -m venv $VenvDir
}

# Install requirements
Write-Host "Installing requirements from requirements.txt..." -ForegroundColor Cyan
& $PythonExe -m pip install --upgrade pip
& $PipExe install -r $ReqFile

# Start document generation
Write-Host "Generating Documentation.docx and presentation.pptx..." -ForegroundColor Green
& $PythonExe $DocScript

# Verify results
$DocxFile = Join-Path $ScriptDir "Documentation.docx"
$PptxFile = Join-Path $ScriptDir "presentation.pptx"

if ((Test-Path $DocxFile) -and (Test-Path $PptxFile)) {
    Write-Host "`nSUCCESS: Documents compiled successfully!" -ForegroundColor Green
    Write-Host "1. Documentation: $DocxFile" -ForegroundColor Gray
    Write-Host "2. Presentation: $PptxFile" -ForegroundColor Gray
} else {
    Write-Error "Failed to generate documentation files. Check logs above."
}
