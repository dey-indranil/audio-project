param(
    [string]$ProjectRoot = (Split-Path -Parent $MyInvocation.MyCommand.Path)
)

$ErrorActionPreference = "Stop"

$ProjectRoot = $ProjectRoot.Trim('"')
$ProjectRoot = [System.IO.Path]::GetFullPath($ProjectRoot)

$FfmpegExe = Join-Path $ProjectRoot "ffmpeg.exe"
$FfprobeExe = Join-Path $ProjectRoot "ffprobe.exe"

if ((Test-Path $FfmpegExe) -and (Test-Path $FfprobeExe)) {
    Write-Host "FFmpeg already installed."
    exit 0
}

$DownloadRoot = Join-Path $ProjectRoot ".ffmpeg-download"
$ZipPath = Join-Path $DownloadRoot "ffmpeg-release-essentials.zip"
$ExtractRoot = Join-Path $DownloadRoot "extract"
$FfmpegUrl = "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip"

Write-Host "Downloading FFmpeg..."
New-Item -ItemType Directory -Force -Path $DownloadRoot | Out-Null

[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
Invoke-WebRequest -Uri $FfmpegUrl -OutFile $ZipPath

if (Test-Path $ExtractRoot) {
    Remove-Item -Recurse -Force $ExtractRoot
}

Write-Host "Extracting FFmpeg..."
New-Item -ItemType Directory -Force -Path $ExtractRoot | Out-Null
Expand-Archive -Path $ZipPath -DestinationPath $ExtractRoot -Force

$ExtractedFfmpeg = Get-ChildItem -Path $ExtractRoot -Recurse -Filter "ffmpeg.exe" | Select-Object -First 1
$ExtractedFfprobe = Get-ChildItem -Path $ExtractRoot -Recurse -Filter "ffprobe.exe" | Select-Object -First 1

if (!$ExtractedFfmpeg -or !$ExtractedFfprobe) {
    throw "Downloaded FFmpeg archive did not contain ffmpeg.exe and ffprobe.exe."
}

Copy-Item -Force $ExtractedFfmpeg.FullName $FfmpegExe
Copy-Item -Force $ExtractedFfprobe.FullName $FfprobeExe

Write-Host "FFmpeg installed to $ProjectRoot."
