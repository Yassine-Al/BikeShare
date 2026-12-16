# Validation locale sans installation et sans modification persistante.
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
$projectPython = Join-Path $projectRoot '.venv\Scripts\python.exe'
$initialPath = $env:PATH
$verificationFailed = $false

try {
    if (-not (Test-Path -LiteralPath $projectPython -PathType Leaf)) {
        throw "Interpreteur absent : $projectPython"
    }
    if (-not (Get-Command latex -ErrorAction SilentlyContinue) -or
        -not (Get-Command dvisvgm -ErrorAction SilentlyContinue)) {
        $texBin = Join-Path $env:LOCALAPPDATA 'Programs\MiKTeX\miktex\bin\x64'
        foreach ($tool in @('latex.exe', 'dvisvgm.exe')) {
            if (-not (Test-Path -LiteralPath (Join-Path $texBin $tool) -PathType Leaf)) {
                throw "Outil MiKTeX absent : $tool dans $texBin"
            }
        }
        $env:PATH = $texBin + ';' + $env:PATH
        Write-Host 'MiKTeX ajoute uniquement au PATH de cette verification.'
    }
    foreach ($tool in @('latex', 'dvisvgm')) {
        $toolCommand = Get-Command $tool -CommandType Application -ErrorAction Stop
        Write-Host "$tool : $($toolCommand.Source)"
        & $toolCommand.Source --version
        if ($LASTEXITCODE -ne 0) { $verificationFailed = $true }
    }
    Push-Location -LiteralPath $projectRoot
    try {
        & $projectPython --version
        if ($LASTEXITCODE -ne 0) { $verificationFailed = $true }
        & $projectPython -m pip check
        if ($LASTEXITCODE -ne 0) { $verificationFailed = $true }
        & $projectPython -m pytest tests -v
        if ($LASTEXITCODE -ne 0) { $verificationFailed = $true }
    }
    finally { Pop-Location }
}
catch {
    Write-Host "Echec de verification : $($_.Exception.Message)" -ForegroundColor Red
    $verificationFailed = $true
}
finally { $env:PATH = $initialPath }

if ($verificationFailed) { exit 1 }
Write-Host 'Validation locale reussie.' -ForegroundColor Green
exit 0
