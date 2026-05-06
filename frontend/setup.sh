#!/bin/bash

# Quine AI - Frontend Installation Script
# This script sets up the entire frontend environment

set -e

echo "╔════════════════════════════════════════════════════════════╗"
echo "║         Quine AI - Frontend Setup                          ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

# Check Node.js installation
echo "📍 Checking Node.js installation..."
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is not installed. Please install from https://nodejs.org/"
    exit 1
fi

NODE_VERSION=$(node -v)
echo "✅ Node.js ${NODE_VERSION} found"

# Check npm installation
echo "📍 Checking npm..."
if ! command -v npm &> /dev/null; then
    echo "❌ npm is not installed"
    exit 1
fi

NPM_VERSION=$(npm -v)
echo "✅ npm ${NPM_VERSION} found"

# Navigate to frontend directory
cd "$(dirname "$0")"
echo ""
echo "📁 Frontend directory: $(pwd)"
echo ""

# Install dependencies
echo "📦 Installing dependencies..."
npm install

# Install dev dependencies
echo "📦 Installing dev dependencies..."
npm install -D tailwindcss postcss autoprefixer eslint

# Create .env if it doesn't exist
if [ ! -f ".env" ]; then
    echo "📝 Creating .env file..."
    cp .env.example .env
    echo "✅ .env created (customize as needed)"
else
    echo "✅ .env already exists"
fi

echo ""
echo "╔════════════════════════════════════════════════════════════╗"
echo "║              Setup Complete! 🎉                            ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""
echo "🚀 Next steps:"
echo ""
echo "1️⃣  Make sure your backend is running:"
echo "    cd /c/Users/sourav.das/Desktop/Quine"
echo "    python -m q1.api"
echo ""
echo "2️⃣  Start the development server:"
echo "    npm run dev"
echo ""
echo "3️⃣  Open your browser to:"
echo "    http://localhost:3000"
echo ""
echo "4️⃣  Login with any email and password"
echo ""
echo "📚 For more information, see:"
echo "   - README.md (overview)"
echo "   - SETUP.md (detailed setup)"
echo "   - ../QUICK_START.md (quick reference)"
echo ""
