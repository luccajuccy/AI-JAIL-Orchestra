#!/usr/bin/env python3
"""
Quick test to verify all imports work correctly.
"""

import sys
from pathlib import Path

# Add project to path
sys.path.insert(0, str(Path(__file__).parent))

print("🧪 Testing Agent Module Imports...\n")

# Test 1: Core modules
print("1️⃣  Testing core imports...")
try:
    from agent.ollama_client import OllamaClient
    print("   ✅ OllamaClient imported")
except Exception as e:
    print(f"   ❌ OllamaClient failed: {e}")
    sys.exit(1)

try:
    from agent.state import StateManager
    print("   ✅ StateManager imported")
except Exception as e:
    print(f"   ❌ StateManager failed: {e}")
    sys.exit(1)

# Test 2: Tools
print("\n2️⃣  Testing tool imports...")
try:
    from agent.tools import (
        BaseTool, ToolResult,
        BashTool, FileTool, SearchTool, TaskTool, TodoTool
    )
    print("   ✅ All tools imported")
except Exception as e:
    print(f"   ❌ Tools failed: {e}")
    sys.exit(1)

# Test 3: Orchestrator
print("\n3️⃣  Testing orchestrator...")
try:
    from agent.orchestrator import Orchestrator
    print("   ✅ Orchestrator imported")
except Exception as e:
    print(f"   ❌ Orchestrator failed: {e}")
    sys.exit(1)

# Test 4: FastAPI app
print("\n4️⃣  Testing FastAPI application...")
try:
    from agent.main import create_app
    print("   ✅ FastAPI app imported")
except Exception as e:
    print(f"   ❌ FastAPI app failed: {e}")
    sys.exit(1)

# Test 5: Package init
print("\n5️⃣  Testing package initialization...")
try:
    import agent
    print("   ✅ Agent package initialized")
except Exception as e:
    print(f"   ❌ Package init failed: {e}")
    sys.exit(1)

print("\n" + "="*60)
print("✅ All imports successful!")
print("="*60)
print("\n📖 Next steps:")
print("   1. Install dependencies: pip install -r requirements.txt")
print("   2. Start Ollama: ollama serve")
print("   3. Run server: python -m agent.main")
print("   4. Test: curl http://localhost:8000/health")
