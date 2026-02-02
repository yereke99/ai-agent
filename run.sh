#!/bin/bash

echo "🚀 Starting AI Agent with MCP..."
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "⚠️  .env file not found. Creating from .env.example..."
    cp .env.example .env
    echo "❗ Please edit .env and add your ANTHROPIC_API_KEY"
    echo "   Then run this script again."
    exit 1
fi

# Check if ANTHROPIC_API_KEY is set
if ! grep -q "ANTHROPIC_API_KEY=sk-ant-" .env; then
    echo "❗ Please set your ANTHROPIC_API_KEY in .env file"
    exit 1
fi

echo "✓ Environment configured"
echo ""
echo "Starting server..."
echo "API will be available at: http://localhost:8000"
echo "API docs at: http://localhost:8000/docs"
echo ""

# Export environment variables
export $(cat .env | xargs)

# Run the server
python -m uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
