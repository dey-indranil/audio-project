param(
    [ValidateSet("cpu", "gpu")]
    [string]$Variant = "cpu",

    [string]$PythonVersion = "3.11.9"
)

$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$BuildRoot = Join-Path $ProjectRoot ".build"
$DistRoot = Join-Path $ProjectRoot "dist"
$PackageName = "audio-project-$Variant-portable"
$PackageRoot = Join-Path $DistRoot $PackageName
$RuntimeRoot = Join-Path $PackageRoot "runtime"
$NupkgPath = Join-Path $BuildRoot "python.$PythonVersion.nupkg"
$ExpandedPythonRoot = Join-Path $BuildRoot "python.$PythonVersion"
$PythonToolsRoot = Join-Path $ExpandedPythonRoot "tools"
$ZipPath = Join-Path $DistRoot "$PackageName.zip"

Write-Host "Building $PackageName with Python $PythonVersion..."

New-Item -ItemType Directory -Force -Path $BuildRoot, $DistRoot | Out-Null

if (Test-Path $PackageRoot) {
    Remove-Item -Recurse -Force $PackageRoot
}
if (Test-Path $ZipPath) {
    Remove-Item -Force $ZipPath
}

New-Item -ItemType Directory -Force -Path $PackageRoot | Out-Null
New-Item -ItemType Directory -Force -Path $RuntimeRoot | Out-Null

if (!(Test-Path $NupkgPath)) {
    $PythonUrl = "https://www.nuget.org/api/v2/package/python/$PythonVersion"
    Write-Host "Downloading portable Python from $PythonUrl..."
    Invoke-WebRequest -Uri $PythonUrl -OutFile $NupkgPath
}

if (Test-Path $ExpandedPythonRoot) {
    Remove-Item -Recurse -Force $ExpandedPythonRoot
}

Write-Host "Extracting portable Python..."
New-Item -ItemType Directory -Force -Path $ExpandedPythonRoot | Out-Null
Expand-Archive -Path $NupkgPath -DestinationPath $ExpandedPythonRoot
if (Test-Path $RuntimeRoot) {
    Remove-Item -Recurse -Force $RuntimeRoot
}
New-Item -ItemType Directory -Force -Path $RuntimeRoot | Out-Null
Get-ChildItem -Force $PythonToolsRoot | Copy-Item -Destination $RuntimeRoot -Recurse -Force

$PythonExe = Join-Path $RuntimeRoot "python.exe"

Write-Host "Bootstrapping pip..."
& $PythonExe -m ensurepip --upgrade
& $PythonExe -m pip install --upgrade pip

if ($Variant -eq "gpu") {
    Write-Host "Installing GPU PyTorch..."
    & $PythonExe -m pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
    Write-Host "Installing GPU audio dependencies..."
    & $PythonExe -m pip install yt-dlp "audio-separator[gpu]"
} else {
    Write-Host "Installing CPU PyTorch..."
    & $PythonExe -m pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
    Write-Host "Installing CPU audio dependencies..."
    & $PythonExe -m pip install yt-dlp "audio-separator[cpu]"
}

$FilesToCopy = @(
    "main.py",
    "separator.py",
    "downloader.py",
    "karaoke.py",
    "run.bat",
    "README.md",
    "ffmpeg.exe",
    "ffprobe.exe"
)

Write-Host "Copying application files..."
foreach ($File in $FilesToCopy) {
    $Source = Join-Path $ProjectRoot $File
    if (!(Test-Path $Source)) {
        throw "Required file missing: $File"
    }
    Copy-Item -Force $Source $PackageRoot
}

New-Item -ItemType Directory -Force -Path (Join-Path $PackageRoot "output") | Out-Null

Write-Host "Writing portable README..."
@"
High-Fidelity Vocal Remover Portable ($Variant)

Usage:
  run.bat "C:\path\to\audio.mp3"
  run.bat "https://www.youtube.com/watch?v=VIDEO_ID"

Notes:
  - Python is bundled in the runtime folder.
  - ffmpeg.exe and ffprobe.exe are bundled in this folder.
  - The first run may download model weights and can take a while.
  - Output files are written under the output folder.
"@ | Set-Content -Encoding ASCII (Join-Path $PackageRoot "README-portable.txt")

Write-Host "Creating zip..."
Compress-Archive -Path (Join-Path $PackageRoot "*") -DestinationPath $ZipPath -Force

Write-Host ""
Write-Host "Done: $ZipPath"
