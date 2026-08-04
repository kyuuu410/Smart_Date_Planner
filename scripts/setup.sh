#!/bin/bash

# Smart Date Planner - Quick Setup Script

echo "🚀 Smart Date Planner - Quick Setup"
echo "===================================="
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "⚠️  .env file not found!"
    echo "📝 Copying .env.example to .env..."
    cp .env.example .env
    echo "✅ Created .env file"
    echo ""
    echo "⚠️  IMPORTANT: Please edit .env and add your API keys!"
    echo "   - GEMINI_API_KEY"
    echo "   - NAVER_CLIENT_ID & NAVER_CLIENT_SECRET"
    echo "   - VITE_NAVER_CLIENT_ID & VITE_NAVER_CLIENT_SECRET"
    echo ""
    read -p "Press Enter after you've added your API keys..."
fi

# Install frontend dependencies
echo "📦 Installing frontend dependencies..."
npm install

# Install backend dependencies
echo "📦 Installing backend dependencies..."
pip install -r backend/requirements.txt

echo ""
echo "✅ Setup complete!"
echo ""
echo "🎯 To run the application:"
echo "   Terminal 1: npm run dev"
echo "   Terminal 2: bash run_backend.sh"
echo ""
echo "🌐 Frontend: http://localhost:5173"
echo "🔧 Backend API: http://localhost:8000"
echo "📚 API Docs: http://localhost:8000/docs"
echo ""
