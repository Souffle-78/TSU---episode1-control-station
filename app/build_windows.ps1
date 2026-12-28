# Build Episode1.exe on Windows (x64).
# Requirements: Python 3.11 x64, Git optional.
# Run in PowerShell from this directory:  .\build_windows.ps1
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

function Invoke-Native {
    param(
        [Parameter(Mandatory = $true)][string]$FilePath,
        [Parameter(Mandatory = $true)][string[]]$Arguments,
        [Parameter(Mandatory = $true)][string]$Description
    )

    # Native programs such as pip and PyInstaller write progress to stderr.
    # Windows PowerShell 5.1 can promote that output to a terminating error
    # when ErrorActionPreference is Stop. Keep the preference at Continue for
    # the native call and decide success from the process exit code instead.
    $previousPreference = $ErrorActionPreference
    try {
        $ErrorActionPreference = "Continue"
        & $FilePath @Arguments
        $exitCode = $LASTEXITCODE
    } finally {
        $ErrorActionPreference = $previousPreference
    }
    if ($exitCode -ne 0) {
        throw "$Description failed with exit code $exitCode"
    }
}

$py = Join-Path $PSScriptRoot ".venv-win\Scripts\python.exe"
if (-not (Test-Path -LiteralPath $py)) {
    Invoke-Native -FilePath "python" -Arguments @("-m", "venv", ".venv-win") -Description "Creating virtual environment"
}
Invoke-Native -FilePath $py -Arguments @("-m", "pip", "install", "--upgrade", "pip") -Description "Upgrading pip"
Invoke-Native -FilePath $py -Arguments @("-m", "pip", "install", "-r", "requirements.txt") -Description "Installing requirements"
Invoke-Native -FilePath $py -Arguments @("-m", "pip", "install", "pyinstaller==6.22.3") -Description "Installing PyInstaller"

foreach ($path in @("build\Episode1", "dist\Episode1", "dist\Episode1-Windows-x64.zip")) {
    if (Test-Path -LiteralPath $path) {
        Remove-Item -LiteralPath $path -Recurse -Force
    }
}

# app/Episode1.spec is the checked-in macOS spec. Keep the Windows-generated
# spec under ignored build/ so an offline build never dirties that file.
$specDir = Join-Path $PSScriptRoot "build\pyinstaller-spec"
New-Item -ItemType Directory -Path $specDir -Force | Out-Null
$repoRoot = Split-Path -Parent $PSScriptRoot

$pyInstallerArgs = @(
    "-m", "PyInstaller",
    "--noconfirm", "--clean", "--windowed",
    "--name", "Episode1",
    "--specpath", $specDir,
    "--icon", (Join-Path $PSScriptRoot "assets\icon.ico"),
    "--add-data", "$(Join-Path $repoRoot 'arm\armctl.py');arm",
    "--add-data", "$(Join-Path $repoRoot 'arm\config\joints.json');arm\config",
    "--add-data", "$(Join-Path $repoRoot 'kinematics\__init__.py');kinematics",
    "--add-data", "$(Join-Path $repoRoot 'kinematics\episode1_model.py');kinematics",
    "--add-data", "$(Join-Path $repoRoot 'kinematics\episode1_poe.py');kinematics",
    "--add-data", "$(Join-Path $PSScriptRoot 'assets');assets",
    "--additional-hooks-dir", (Join-Path $PSScriptRoot "hooks"),
    "--collect-all", "numpy",
    "--collect-submodules", "x42s_stepper",
    "--collect-submodules", "can",
    "--collect-submodules", "serial",
    "--collect-submodules", "episode1_app",
    (Join-Path $PSScriptRoot "main.py")
)
Invoke-Native -FilePath $py -Arguments $pyInstallerArgs -Description "PyInstaller build"

if (-not (Test-Path -LiteralPath "dist\Episode1\Episode1.exe")) {
    throw "PyInstaller completed without producing dist\Episode1\Episode1.exe"
}

Compress-Archive -Path "dist\Episode1\*" -DestinationPath "dist\Episode1-Windows-x64.zip" -Force
$zipHash = (Get-FileHash -LiteralPath "dist\Episode1-Windows-x64.zip" -Algorithm SHA256).Hash.ToLowerInvariant()
Write-Host "Built: $PWD\dist\Episode1\Episode1.exe"
Write-Host "Zip:   $PWD\dist\Episode1-Windows-x64.zip"
Write-Host "SHA256: $zipHash"
