#!/bin/bash

echo "🚀 Starting MediPass AI Backend..."
echo "=================================="

# Check if in correct directory
if [ ! -d "backend" ]; then
    echo "❌ Error: backend directory not found"
    echo "   Run this script from the medipass-ai-mvp root directory"
    exit 1
fi

cd backend

# Check if venv exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate venv
echo "🔧 Activating virtual environment..."
source venv/bin/activate 2>/dev/null || . venv/Scripts/activate 2>/dev/null

# Install requirements
if [ ! -f "venv/.installed" ]; then
    echo "📥 Installing dependencies..."
    pip install -q -r requirements.txt
    touch venv/.installed
else
    echo "✅ Dependencies already installed"
fi

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "⚙️  Creating .env from .env.example..."
    cp .env.example .env
fi

echo "=================================="
echo "✅ Backend ready!"
echo "📡 Starting server at http://localhost:8000"
echo "📚 API Docs: http://localhost:8000/docs"
echo "=================================="
echo ""

# Run the server
python -m app.main
