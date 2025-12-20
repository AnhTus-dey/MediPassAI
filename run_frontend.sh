#!/bin/bash

echo "🎨 Starting MediPass AI Frontend..."
echo "===================================="

# Check if in correct directory
if [ ! -d "frontend" ]; then
    echo "❌ Error: frontend directory not found"
    echo "   Run this script from the medipass-ai-mvp root directory"
    exit 1
fi

cd frontend

# Check if node_modules exists
if [ ! -d "node_modules" ]; then
    echo "📦 Installing dependencies..."
    npm install --force
else
    echo "✅ Dependencies already installed"
fi

echo "===================================="
echo "✅ Frontend ready!"
echo "🌐 Starting server at http://localhost:3000"
echo "📡 Backend proxy: http://localhost:8000"
echo "===================================="
echo ""

# Run the dev server
npm run dev
