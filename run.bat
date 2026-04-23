@echo off
setlocal

:: Add the app directory to PATH so yt-dlp and audio-separator can find ffmpeg.exe
set "APP_DIR=%~dp0"
set "PATH=%APP_DIR%;%PATH%"

if "%~1"=="" (
    echo Usage: run.bat ^<youtube_url_or_local_file^>
    exit /b 1
)

if exist "%APP_DIR%runtime\python.exe" (
    set "PYTHON_EXE=%APP_DIR%runtime\python.exe"
) else if exist "%APP_DIR%venv\Scripts\python.exe" (
    set "PYTHON_EXE=%APP_DIR%venv\Scripts\python.exe"
) else (
    echo Error: Could not find bundled Python at runtime\python.exe or dev Python at venv\Scripts\python.exe.
    echo Run setup.bat for development, or build a portable package with build_portable.ps1.
    exit /b 1
)

echo Starting Vocal Remover...
"%PYTHON_EXE%" "%APP_DIR%main.py" %*
