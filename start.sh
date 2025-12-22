#!/bin/bash

# Pharmacy Assistant Startup Script

echo "🏥 Pharmacy Assistant - AI-Powered Conversational Agent"
echo "======================================================"
echo ""

# Check if .env file exists
if [ ! -f .env ]; then
    echo "⚠️  .env file not found!"
    echo "Creating .env from .env.example..."
    cp .env.example .env
    echo ""
    echo "⚠️  IMPORTANT: Please edit .env and add your OPENAI_API_KEY"
    echo "   Run: nano .env"
    echo "   Then run this script again."
    exit 1
fi

# Check if OPENAI_API_KEY is set
if grep -q "your_openai_api_key_here" .env; then
    echo "⚠️  Please update your OPENAI_API_KEY in .env file"
    echo "   Run: nano .env"
    exit 1
fi

echo "✅ Configuration found"
echo ""
echo "🚀 Starting services..."
echo ""

# Start docker-compose
docker-compose up --build

echo ""
echo "👋 Pharmacy Assistant stopped"
