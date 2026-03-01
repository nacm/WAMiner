#!/bin/bash

# Frontend Quick Start Script
# Installs dependencies and starts the development server

set -e

echo "============================================"
echo "MineExplorer Frontend - Quick Start"
echo "============================================"
echo ""

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is not installed!"
    echo "Please install Node.js 18+ from https://nodejs.org/"
    exit 1
fi

NODE_VERSION=$(node -v | cut -d'v' -f2 | cut -d'.' -f1)
if [ "$NODE_VERSION" -lt 18 ]; then
    echo "❌ Node.js version 18+ is required (found: $(node -v))"
    exit 1
fi

echo "✅ Node.js version: $(node -v)"
echo ""

# Navigate to frontend directory
cd "$(dirname "$0")"

# Sync local development data if available
mkdir -p public/local-data
if [ -f "../data/raw/ga_drill_holes/extracted_drillholes.csv" ]; then
    echo "📂 Local drill-hole data found. Syncing to frontend/public/local-data/..."
    cp "../data/raw/ga_drill_holes/extracted_drillholes.csv" "public/local-data/extracted_drillholes.csv"
    echo "✅ Synced local drill-hole CSV"
elif [ -f "../data/raw/ga_drill_holes/example_wa_drill_data.csv" ]; then
    echo "📂 Using example local drill-hole data for development..."
    cp "../data/raw/ga_drill_holes/example_wa_drill_data.csv" "public/local-data/extracted_drillholes.csv"
    echo "✅ Synced example drill-hole CSV"
else
    echo "⚠️  No local drill-hole CSV found in ../data/raw/ga_drill_holes/"
fi

# Create .env if it doesn't exist
if [ ! -f .env ]; then
    echo "📝 Creating .env file..."
    cp .env.example .env
    echo "✅ Created .env file from .env.example"
    echo ""
fi

# Install dependencies
if [ ! -d "node_modules" ]; then
    echo "📦 Installing dependencies..."
    npm install
    echo "✅ Dependencies installed"
    echo ""
else
    echo "✅ Dependencies already installed"
    echo ""
fi

# Display configuration
echo "📋 Configuration:"
echo "   API URL: $(grep VITE_API_URL .env | cut -d'=' -f2)"
echo "   Default Location: $(grep VITE_DEFAULT_LAT .env | cut -d'=' -f2), $(grep VITE_DEFAULT_LNG .env | cut -d'=' -f2)"
echo "   Local Dev CSV: public/local-data/extracted_drillholes.csv"
echo ""

# Start the development server
echo "🚀 Starting development server..."
echo "   Local:   http://localhost:3000"
echo "   Network: http://$(ipconfig getifaddr en0 2>/dev/null || hostname):3000"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

npm run dev
