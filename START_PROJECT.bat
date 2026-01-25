@echo off
REM FraudSense AI - Quick Start Script for Windows

echo.
echo ========================================
echo FraudSense AI - Project Startup
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://www.python.org/
    pause
    exit /b 1
)

REM Check if Node.js is installed
node --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Node.js is not installed or not in PATH
    echo Please install Node.js from https://nodejs.org/
    pause
    exit /b 1
)

echo Python version:
python --version
echo.
echo Node.js version:
node --version
echo.

REM Start Backend
echo Starting Backend Server...
echo.
start cmd /k "cd backend && pip install -r requirements.txt && python main.py"

REM Wait for backend to start
timeout /t 5 /nobreak

REM Start Frontend
echo Starting Frontend Server...
echo.
start cmd /k "cd fraudsense-frontend && npm install && npm run dev"

REM Wait for frontend to start
timeout /t 5 /nobreak

echo.
echo ========================================
echo FraudSense AI is Starting!
echo ========================================
echo.
echo Backend:  http://localhost:8000
echo Frontend: http://localhost:3000
echo.
echo Opening browser...
timeout /t 3 /nobreak

REM Open browser
start http://localhost:3000

echo.
echo Project is running! Check the browser windows.
echo Press Ctrl+C in each terminal to stop the servers.
echo.
pause
