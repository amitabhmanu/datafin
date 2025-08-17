@echo off
REM PDF Data Extraction Tool - Environment Setup Script (Windows)

echo Setting up PDF Data Extraction Tool environment...

REM Check if Python 3.8+ is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python 3.8+ is required but not found.
    exit /b 1
)

echo Python is installed.

REM Create virtual environment
echo Creating virtual environment...
python -m venv venv

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip

REM Install dependencies
echo Installing dependencies...
pip install -r requirements.txt

echo Environment setup complete!
echo To activate the virtual environment, run: venv\Scripts\activate.bat
pause
