@echo off
setlocal
echo Setting up Audio Project on a new machine...

:: Check for python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Error: Python is not installed or not in your PATH.
    echo Please install Python 3.11 from python.org and try again.
    pause
    exit /b 1
)

:: Get Python Version
for /f "delims=" %%I in ('python -c "import sys; print(str(sys.version_info.major) + '.' + str(sys.version_info.minor))"') do set "PYTHON_VERSION=%%I"

if not "%PYTHON_VERSION%"=="3.10" if not "%PYTHON_VERSION%"=="3.11" (
    echo [CRITICAL ERROR]: You are using Python %PYTHON_VERSION%.
    echo The dependency 'diffq-fixed' does not have pre-built packages for Python 3.12+ yet, which is why it fails to build.
    echo Please UNINSTALL Python %PYTHON_VERSION% and install Python 3.11 from python.org!
    pause
    exit /b 1
)

echo Python %PYTHON_VERSION% detected. Good to go!

set "PROJECT_ROOT=%~dp0"
if "%PROJECT_ROOT:~-1%"=="\" set "PROJECT_ROOT=%PROJECT_ROOT:~0,-1%"

echo Checking FFmpeg...
powershell -NoProfile -ExecutionPolicy Bypass -File "%PROJECT_ROOT%\install_ffmpeg.ps1" -ProjectRoot "%PROJECT_ROOT%"
if errorlevel 1 (
    echo Error: Failed to install FFmpeg.
    echo You can also install it manually by placing ffmpeg.exe and ffprobe.exe in this folder.
    pause
    exit /b 1
)

echo.
set /p has_gpu="Does this laptop have an NVIDIA GPU? (Y/N): "
if /i "%has_gpu%"=="Y" (
    set "TORCH_INDEX=cu121"
    set "SEP_PACKAGE=audio-separator[gpu]"
) else (
    set "TORCH_INDEX=cpu"
    set "SEP_PACKAGE=audio-separator[cpu]"
)

set "VENV_PYTHON=venv\Scripts\python.exe"

if exist "%VENV_PYTHON%" (
    echo Using existing virtual environment.
) else (
    echo Creating virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo Error: Failed to create the virtual environment.
        echo Try deleting the venv folder and running setup.bat again.
        pause
        exit /b 1
    )
)

echo Checking pip inside the virtual environment...
"%VENV_PYTHON%" -m pip --version >nul 2>&1
if errorlevel 1 (
    echo pip is missing or broken. Repairing it with ensurepip...
    "%VENV_PYTHON%" -m ensurepip --upgrade
    if errorlevel 1 (
        echo Error: Failed to repair pip in the virtual environment.
        pause
        exit /b 1
    )
)

echo Installing/upgrading pip...
"%VENV_PYTHON%" -m pip install --upgrade pip
if errorlevel 1 (
    echo Error: Failed to upgrade pip.
    pause
    exit /b 1
)

echo Installing PyTorch...
"%VENV_PYTHON%" -m pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/%TORCH_INDEX%
if errorlevel 1 (
    echo Error: Failed to install PyTorch.
    pause
    exit /b 1
)

echo Installing Audio Separator...
"%VENV_PYTHON%" -m pip install yt-dlp "%SEP_PACKAGE%"
if errorlevel 1 (
    echo Error: Failed to install Audio Separator.
    pause
    exit /b 1
)

echo.
echo Setup Complete! You can now use run.bat
pause
