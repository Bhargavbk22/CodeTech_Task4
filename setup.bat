@echo off
REM Quick start script for Windows

setlocal enabledelayedexpansion

echo.
echo ==========================================
echo   Recommendation Engine - Quick Start
echo ==========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH
    echo Please install Python 3.8+ and add it to PATH
    pause
    exit /b 1
)

echo [1/4] Creating virtual environment...
if not exist "venv" (
    python -m venv venv
    if errorlevel 1 (
        echo [ERROR] Failed to create virtual environment
        pause
        exit /b 1
    )
    echo [OK] Virtual environment created
) else (
    echo [OK] Virtual environment already exists
)

echo.
echo [2/4] Activating virtual environment...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo [ERROR] Failed to activate virtual environment
    pause
    exit /b 1
)
echo [OK] Virtual environment activated

echo.
echo [3/4] Installing dependencies...
pip install -q -r requirements.txt
if errorlevel 1 (
    echo [ERROR] Failed to install dependencies
    pause
    exit /b 1
)
echo [OK] Dependencies installed

echo.
echo [4/4] Training ML models...
python train.py
if errorlevel 1 (
    echo [WARNING] Model training had issues
    echo Continue anyway? (Press any key)
    pause
)

echo.
echo ==========================================
echo   Setup Complete!
echo ==========================================
echo.
echo Next steps:
echo   1. Run the server: 
echo      uvicorn app.main:app --reload
echo.
echo   2. Access API:
echo      - Swagger UI: http://localhost:8000/docs
echo      - API: http://localhost:8000/api/v1/
echo.
echo   3. Test endpoints:
echo      curl http://localhost:8000/api/v1/health
echo      curl "http://localhost:8000/api/v1/recommend/1"
echo.
echo ==========================================
echo.

pause
