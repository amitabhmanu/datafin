@echo off
REM DataFin Backend Startup Script for Windows
REM This script starts the FastAPI backend server

echo 🚀 Starting DataFin Backend Server...

REM Check if virtual environment exists
if not exist "venv\Scripts\python.exe" (
    echo ❌ Virtual environment not found. Please run setup_environment.bat first.
    pause
    exit /b 1
)

REM Check if backend directory exists
if not exist "backend" (
    echo ❌ Backend directory not found.
    pause
    exit /b 1
)

REM Get configuration from environment or use defaults
if "%BACKEND_PORT%"=="" set BACKEND_PORT=5001
if "%BACKEND_HOST%"=="" set BACKEND_HOST=0.0.0.0

echo ✅ Starting FastAPI server on %BACKEND_HOST%:%BACKEND_PORT%
echo 📖 API documentation will be available at: http://localhost:%BACKEND_PORT%/docs
echo 🔍 Health check available at: http://localhost:%BACKEND_PORT%/api/health

REM Start the FastAPI backend using virtual environment Python
venv\Scripts\python.exe -m uvicorn backend.app:app --host %BACKEND_HOST% --port %BACKEND_PORT% --reload

pause
