@echo off
:: Add the current directory to PATH so yt-dlp and audio-separator can find ffmpeg.exe
set PATH=%~dp0;%PATH%

if "%~1"=="" (
    echo Usage: run.bat ^<youtube_url_or_local_file^>
    exit /b 1
)

echo Starting Vocal Remover...
.\venv\Scripts\python.exe main.py %*
