#!/bin/bash

echo "🚀 Starting MediPass AI Backend..."
echo "=================================="

# Check if in correct directory
if [ ! -d "backend" ]; then
    echo "❌ Error: backend directory not found"
    echo "👉 Run this script from the medipass-ai-mvp root directory"
    exit 1
fi

cd backend || exit 1

# Detect python
PYTHON_CMD=python
if command -v python3 &>/dev/null; then
    PYTHON_CMD=python3
fi

echo "🐍 Using Python: $($PYTHON_CMD --version)"

# Create venv if not exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    $PYTHON_CMD -m venv venv
fi

# Activate venv (Linux/macOS / Windows)
echo "🔧 Activating virtual environment..."
if [ -f "venv/bin/activate" ]; then
    source venv/bin/activate
elif [ -f "venv/Scripts/activate" ]; then
    source venv/Scripts/activate
else
    echo "❌ Cannot activate virtual environment"
    exit 1
fi

# Upgrade pip
echo "⬆️  Upgrading pip..."
pip install --upgrade pip -q

# Install torch separately if not installed
if ! python - <<EOF >/dev/null 2>&1
import torch
EOF
then
    echo "🔥 Installing torch & torchvision (CPU)..."
    pip install torch torchvision
else
    echo "✅ Torch already installed"
fi

# Install other dependencies
echo "📥 Installing backend dependencies..."
pip install -r requirements.txt

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "⚙️  Creating .env from .env.example..."
    cp .env.example .env
fi

echo "=================================="
echo "✅ Backend ready!"
echo "📡 Server: http://localhost:8000"
echo "📚 API Docs: http://localhost:8000/docs"
echo "=================================="
echo ""

# Run the server
python -m app.main
