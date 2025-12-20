#!/bin/bash

echo "========================================"
echo "MEDIPASS AI - BACKEND STARTUP"
echo "========================================"
echo

echo "[1/3] Activating virtual environment..."
if [ -d "venv" ]; then
    source venv/bin/activate
    echo "✓ Virtual environment activated"
else
    echo "! No virtual environment found"
    echo "! Run: python3 -m venv venv"
    echo "! Then: source venv/bin/activate"
    echo "! Then: pip install -r requirements.txt"
    exit 1
fi

echo
echo "[2/3] Checking dependencies..."
if ! python -c "import fastapi" 2>/dev/null; then
    echo "! FastAPI not installed"
    echo "! Installing dependencies..."
    pip install -r requirements.txt
fi

echo
echo "[3/3] Starting server..."
echo
echo "Server running at: http://localhost:8000"
echo "API docs at: http://localhost:8000/docs"
echo "Press Ctrl+C to stop"
echo
python app/main.py
