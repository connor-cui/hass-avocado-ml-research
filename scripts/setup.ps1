param([string]$Python = 'python', [switch]$CheckOnly)
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
$projectRoot = Split-Path -Parent $PSScriptRoot
$venvPython = Join-Path $projectRoot '.venv/Scripts/python.exe'
$savedPythonPath = $env:PYTHONPATH
$savedBytecode = $env:PYTHONDONTWRITEBYTECODE
$savedMatplotlib = $env:MPLCONFIGDIR
Push-Location $projectRoot
try {
    # Prevent an inherited scratch-library path from contaminating this environment.
    $env:PYTHONPATH = $null
    $env:PYTHONDONTWRITEBYTECODE = '1'
    $env:MPLCONFIGDIR = Join-Path $projectRoot 'tmp/matplotlib'
    if (-not (Test-Path -LiteralPath $venvPython)) {
        if ($CheckOnly) { throw 'No project .venv exists; CheckOnly never creates an environment.' }
        & $Python --version
        if ($LASTEXITCODE -ne 0) { throw 'Python unavailable. Pass -Python with a Python 3.11/3.12 executable.' }
        & $Python -m venv .venv
        if ($LASTEXITCODE -ne 0) { throw 'Virtual environment creation failed.' }
    }
    & $venvPython --version
    if ($LASTEXITCODE -ne 0) { throw 'Virtual environment is not usable.' }
    if (-not $CheckOnly) {
        & $venvPython -m pip install --disable-pip-version-check -r requirements.txt
        if ($LASTEXITCODE -ne 0) { throw 'Dependency installation failed.' }
    }
    & $venvPython -m pip check
    if ($LASTEXITCODE -ne 0) { throw 'Dependency compatibility check failed.' }
    foreach ($relative in @('results/model/current', 'data/synthetic')) {
        New-Item -ItemType Directory -Path (Join-Path $projectRoot $relative) -Force | Out-Null
    }
    # Inner quotes are single quotes: Windows PowerShell 5.1 strips embedded double quotes from native arguments.
    & $venvPython -c "import numpy, pandas, scipy, matplotlib, nbformat, cv2; print('All project imports passed.')"
    if ($LASTEXITCODE -ne 0) { throw 'Import verification failed.' }
    if ($CheckOnly) { Write-Host 'CheckOnly passed: existing dependencies usable; nothing installed.' }
    else { Write-Host 'Setup complete. Run: .\.venv\Scripts\python.exe tests/check_model.py' }
} finally {
    $env:PYTHONPATH = $savedPythonPath
    $env:PYTHONDONTWRITEBYTECODE = $savedBytecode
    $env:MPLCONFIGDIR = $savedMatplotlib
    Pop-Location
}
