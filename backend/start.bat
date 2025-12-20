@echo off
echo ========================================
echo MEDIPASS AI - BACKEND STARTUP
echo ========================================
echo.

echo [1/3] Activating virtual environment...
if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
    echo ✓ Virtual environment activated
) else (
    echo ! No virtual environment found
    echo ! Run: python -m venv venv
    echo ! Then: venv\Scripts\activate
    echo ! Then: pip install -r requirements.txt
    pause
    exit
)

echo.
echo [2/3] Checking dependencies...
pip show fastapi >nul 2>&1
if errorlevel 1 (
    echo ! FastAPI not installed
    echo ! Installing dependencies...
    pip install -r requirements.txt
)

echo.
echo [3/3] Starting server...
echo.
echo Server running at: http://localhost:8000
echo API docs at: http://localhost:8000/docs
echo Press Ctrl+C to stop
echo.
python app\main.py
