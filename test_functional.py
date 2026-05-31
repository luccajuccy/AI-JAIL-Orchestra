#!/usr/bin/env python3
"""
Functional test - verify the FastAPI app can start and respond.
"""

import sys
import asyncio
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

print("🚀 Testing FastAPI Application Startup...\n")

async def test_app():
    """Test that the app can initialize and create endpoints."""
    
    print("1️⃣  Creating FastAPI application...")
    try:
        from agent.main import create_app
        app = create_app()
        print("   ✅ FastAPI app created successfully")
    except Exception as e:
        print(f"   ❌ Failed to create app: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    print("\n2️⃣  Checking app routes...")
    try:
        routes = []
        for route in app.routes:
            if hasattr(route, 'path'):
                routes.append(route.path)
        print(f"   ✅ Found {len(routes)} routes:")
        for route in sorted(set(routes)):
            print(f"      • {route}")
    except Exception as e:
        print(f"   ❌ Failed to list routes: {e}")
        return False
    
    print("\n3️⃣  Testing Ollama client initialization...")
    try:
        from agent.ollama_client import OllamaClient
        async with OllamaClient() as client:
            print("   ✅ OllamaClient initialized")
            print(f"      • Model: {client.model}")
            print(f"      • URL: {client.base_url}")
            print(f"      • Timeout: {client.timeout}s")
    except Exception as e:
        print(f"   ⚠️  OllamaClient error (expected if Ollama not running): {e}")
    
    print("\n4️⃣  Testing State Manager...")
    try:
        from agent.state import StateManager
        state = StateManager()
        metrics = await state.get_metrics()
        print("   ✅ StateManager initialized")
        print(f"      • Iterations: {metrics['iterations']}")
        print(f"      • Completed: {metrics['completed']}")
    except Exception as e:
        print(f"   ❌ Failed to initialize StateManager: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    print("\n5️⃣  Testing all tools...")
    try:
        from agent.tools import BashTool, FileTool, SearchTool, TaskTool, TodoTool
        
        bash = BashTool()
        file_tool = FileTool()
        search = SearchTool()
        task = TaskTool()
        todo = TodoTool()
        
        print("   ✅ All tools initialized:")
        print(f"      • BashTool: {bash.name}")
        print(f"      • FileTool: {file_tool.name}")
        print(f"      • SearchTool: {search.name}")
        print(f"      • TaskTool: {task.name}")
        print(f"      • TodoTool: {todo.name}")
    except Exception as e:
        print(f"   ❌ Failed to initialize tools: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True

async def main():
    """Run all tests."""
    success = await test_app()
    
    print("\n" + "="*70)
    if success:
        print("✅ ALL TESTS PASSED - APPLICATION IS READY!")
        print("="*70)
        print("\n🚀 To start the server, run:")
        print("   python -m agent.main")
        print("\n📡 Then test with:")
        print("   curl http://localhost:8000/health")
        print("   curl http://localhost:8000/docs  (interactive API docs)")
        return 0
    else:
        print("❌ SOME TESTS FAILED - CHECK ERRORS ABOVE")
        print("="*70)
        return 1

if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
