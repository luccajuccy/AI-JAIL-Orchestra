#!/bin/bash
# AI Jail v2.0 - Startup script
# Async-first, low-memory optimized agent

set -e

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_PATH="$PROJECT_ROOT/venv"

echo "🚀 AI Jail v2.0 - Startup"
echo "📁 Project root: $PROJECT_ROOT"

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 not found"
    exit 1
fi

echo "✅ Python $(python3 --version)"

# Create venv if needed
if [ ! -d "$VENV_PATH" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv "$VENV_PATH"
fi

# Activate venv
echo "🔧 Activating virtual environment..."
source "$VENV_PATH/bin/activate"

# Install requirements
echo "📥 Installing dependencies..."
pip install -q --upgrade pip
pip install -q -r "$PROJECT_ROOT/requirements.txt"

echo "✅ Environment ready!"

# Check Ollama
echo "🤖 Checking Ollama availability..."
if ! curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo "⚠️  Ollama not available at http://localhost:11434"
    echo "   Start Ollama with: ollama serve"
    echo "   Download model: ollama pull deepseek-coder:latest"
else
    echo "✅ Ollama is available"
fi

# Run FastAPI server
echo "🌐 Starting FastAPI server..."
cd "$PROJECT_ROOT"
python -m agent.main
