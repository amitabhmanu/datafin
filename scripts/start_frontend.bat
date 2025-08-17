@echo off
REM DataFin Frontend Startup Script for Windows
REM This script starts the React frontend development server

echo 🚀 Starting DataFin Frontend Development Server...
echo ==========================================

REM Check if Node.js is installed
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Node.js is not installed. Please install Node.js first.
    echo    Download from: https://nodejs.org/
    pause
    exit /b 1
)

REM Check if npm is installed
npm --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ npm is not installed. Please install npm first.
    pause
    exit /b 1
)

REM Check if frontend directory exists
if not exist "frontend" (
    echo ❌ Frontend directory not found.
    pause
    exit /b 1
)

REM Navigate to frontend directory
cd frontend

REM Check if node_modules exists
if not exist "node_modules" (
    echo 📦 Installing frontend dependencies...
    npm install
    if %errorlevel% neq 0 (
        echo ❌ Failed to install dependencies
        pause
        exit /b 1
    )
    echo ✅ Dependencies installed successfully
)

REM Get configuration from environment or use defaults
if "%FRONTEND_PORT%"=="" set FRONTEND_PORT=3000
if "%BACKEND_PORT%"=="" set BACKEND_PORT=5001

echo 🌐 Starting React development server...
echo    The app will open at: http://localhost:%FRONTEND_PORT%
echo    Backend API expected at: http://localhost:%BACKEND_PORT%
echo    Press Ctrl+C to stop the server
echo.

REM Start the React development server
npm start
