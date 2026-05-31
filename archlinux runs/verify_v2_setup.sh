#!/bin/bash
# AI Jail v2.0 - Verification Script
# Checks that all files have been created and are ready to use

set -e

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_PATH="$PROJECT_ROOT/venv"

echo "╔══════════════════════════════════════════════════════════╗"
echo "║  AI Jail v2.0 - Installation & Setup Verification        ║"
echo "╚══════════════════════════════════════════════════════════╝"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

check_file() {
    if [ -f "$1" ]; then
        echo -e "${GREEN}✓${NC} $1"
        return 0
    else
        echo -e "${RED}✗${NC} $1 (MISSING)"
        return 1
    fi
}

check_dir() {
    if [ -d "$1" ]; then
        echo -e "${GREEN}✓${NC} $1/"
        return 0
    else
        echo -e "${RED}✗${NC} $1/ (MISSING)"
        return 1
    fi
}

failed_checks=0

echo ""
echo "📦 Checking Agent Module Structure..."
check_dir "agent" || ((failed_checks++))
check_dir "agent/tools" || ((failed_checks++))
check_file "agent/__init__.py" || ((failed_checks++))
check_file "agent/main.py" || ((failed_checks++))
check_file "agent/orchestrator.py" || ((failed_checks++))
check_file "agent/ollama_client.py" || ((failed_checks++))
check_file "agent/state.py" || ((failed_checks++))
check_file "agent/tools/__init__.py" || ((failed_checks++))
check_file "agent/tools/base.py" || ((failed_checks++))
check_file "agent/tools/bash.py" || ((failed_checks++))
check_file "agent/tools/file.py" || ((failed_checks++))
check_file "agent/tools/search.py" || ((failed_checks++))
check_file "agent/tools/task.py" || ((failed_checks++))
check_file "agent/tools/todo.py" || ((failed_checks++))

echo ""
echo "📚 Checking Documentation Files..."
check_file "README_V2.md" || ((failed_checks++))
check_file "QUICKSTART_V2.md" || ((failed_checks++))
check_file "MIGRATION_V1_TO_V2.md" || ((failed_checks++))
check_file "V2_IMPLEMENTATION_SUMMARY.md" || ((failed_checks++))
check_file "INDEX_V2.md" || ((failed_checks++))

echo ""
echo "⚙️  Checking Configuration Files..."
check_file "config.py" || ((failed_checks++))
check_file "requirements.txt" || ((failed_checks++))
check_file "run_v2.sh" || ((failed_checks++))

echo ""
echo "🔧 Checking Example Files..."
check_file "example_v2_usage.py" || ((failed_checks++))

echo ""
echo "🔄 Checking Original Files (v1.0 compatibility)..."
check_file "agente.py" || ((failed_checks++))
check_file "PROJECT_REFERENCE.md" || ((failed_checks++))
check_file "PROGRESS.md" || ((failed_checks++))

echo ""
echo "════════════════════════════════════════════════════════════"

if [ $failed_checks -eq 0 ]; then
    echo -e "${GREEN}✅ All files present!${NC}"
    echo ""
    echo "📊 Installation Summary:"
    echo "   • Agent module: 12 Python files ✓"
    echo "   • Documentation: 5 guides ✓"
    echo "   • Configuration: 3 files ✓"
    echo "   • Examples: 1 script ✓"
    echo "   • V1.0 compatibility: ✓"
    echo ""
    echo "🚀 Next Steps:"
    echo "   1. Install dependencies:"
    echo "      pip install -r requirements.txt"
    echo ""
    echo "   2. Start Ollama (in separate terminal):"
    echo "      ollama serve"
    echo ""
    echo "   3. Start FastAPI server:"
    echo "      python -m agent.main"
    echo ""
    echo "   4. Test in another terminal:"
    echo "      curl http://localhost:8000/health"
    echo ""
    echo "📖 Documentation:"
    echo "   • Quick start:     QUICKSTART_V2.md"
    echo "   • Full reference:  README_V2.md"
    echo "   • Migration guide: MIGRATION_V1_TO_V2.md"
    echo "   • API docs:        http://localhost:8000/docs"
    echo ""
else
    echo -e "${RED}❌ $failed_checks file(s) missing!${NC}"
    echo ""
    echo "Please run the setup script:"
    echo "  ./run_v2.sh"
    exit 1
fi

echo "════════════════════════════════════════════════════════════"
