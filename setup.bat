@echo off
setlocal enabledelayedexpansion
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
for /f "tokens=2" %%I in ('python -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')"') do set PYTHON_VERSION=%%I

if not "%PYTHON_VERSION%"=="3.10" if not "%PYTHON_VERSION%"=="3.11" (
    echo [CRITICAL ERROR]: You are using Python %PYTHON_VERSION%.
    echo The dependency 'diffq-fixed' does not have pre-built packages for Python 3.12+ yet, which is why it fails to build.
    echo Please UNINSTALL Python %PYTHON_VERSION% and install Python 3.11 from python.org!
    pause
    exit /b 1
)

echo Python %PYTHON_VERSION% detected. Good to go!

echo.
set /p has_gpu="Does this laptop have an NVIDIA GPU? (Y/N): "
if /i "%has_gpu%"=="Y" (
    set TORCH_CMD=pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
    set SEP_CMD=pip install yt-dlp "audio-separator[gpu]"
) else (
    set TORCH_CMD=pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
    set SEP_CMD=pip install yt-dlp "audio-separator[cpu]"
)

echo Creating virtual environment...
python -m venv venv

echo Activating virtual environment and installing requirements...
call venv\Scripts\activate.bat
python -m pip install --upgrade pip

echo Installing PyTorch...
%TORCH_CMD%

echo Installing Audio Separator...
%SEP_CMD%

echo.
echo Setup Complete! You can now use run.bat
pause
