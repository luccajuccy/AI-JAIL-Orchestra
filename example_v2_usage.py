#!/usr/bin/env python3
"""
AI Jail v2.0 - Example Usage Script
Demonstrates how to use the async agent directly in Python code.
"""

import asyncio
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from agent.ollama_client import OllamaClient
from agent.state import StateManager
from agent.orchestrator import Orchestrator
from agent.tools import BashTool, FileTool


async def example_1_basic_tools():
    """Example 1: Using tools directly."""
    print("\n" + "="*60)
    print("EXAMPLE 1: Using Tools Directly")
    print("="*60)
    
    # Create tools
    bash = BashTool()
    file_tool = FileTool()
    
    # Execute bash command
    print("\n1. Running bash command:")
    result = await bash.execute(command="python --version")
    print(f"   Success: {result.success}")
    print(f"   Output: {result.output}")
    
    # Read file
    print("\n2. Reading file:")
    result = await file_tool.execute(
        action="read",
        path="README.md"
    )
    if result.success:
        print(f"   Read {len(result.output)} characters from README.md")
    else:
        print(f"   Error: {result.error}")
    
    # Write file
    print("\n3. Writing file:")
    result = await file_tool.execute(
        action="write",
        path="test_output.txt",
        content="Hello from v2.0 async agent!"
    )
    print(f"   Success: {result.success}")
    print(f"   Message: {result.output}")


async def example_2_state_management():
    """Example 2: Managing project state."""
    print("\n" + "="*60)
    print("EXAMPLE 2: State Management")
    print("="*60)
    
    state = StateManager()
    
    # Read current state
    print("\n1. Reading project reference:")
    reference = await state.read_reference()
    print(f"   Length: {len(reference)} characters")
    
    # Check metrics
    print("\n2. Getting metrics:")
    metrics = await state.get_metrics()
    print(f"   Iterations: {metrics['iterations']}")
    print(f"   Completed: {metrics['completed']}")
    print(f"   Has reference: {metrics['has_reference']}")
    
    # Record an action
    print("\n3. Recording action:")
    success = await state.append_action(
        iteration=1,
        action="test_action",
        status="OK",
        details="Example action from v2.0"
    )
    print(f"   Recorded: {success}")


async def example_3_orchestrator_simple():
    """Example 3: Using orchestrator for single iterations."""
    print("\n" + "="*60)
    print("EXAMPLE 3: Simple Orchestrator Usage")
    print("="*60)
    
    async with OllamaClient() as ollama:
        state = StateManager()
        orchestrator = Orchestrator(ollama=ollama, state=state)
        
        # Check Ollama availability
        print("\n1. Checking Ollama availability...")
        available = await ollama.check_availability()
        print(f"   Ollama available: {available}")
        
        if available:
            # Run one iteration
            print("\n2. Running one iteration...")
            should_continue = await orchestrator.run_iteration()
            print(f"   Iteration completed")
            print(f"   Continue next? {should_continue}")
            
            # Check status
            print("\n3. Orchestrator status:")
            status = await orchestrator.get_full_status()
            print(f"   Iteration: {status['iteration']}")
            print(f"   Successful actions: {status['metrics']['successful_actions']}")
            print(f"   Failed actions: {status['metrics']['failed_actions']}")


async def example_4_orchestrator_with_middleware():
    """Example 4: Orchestrator with custom middleware."""
    print("\n" + "="*60)
    print("EXAMPLE 4: Orchestrator with Middleware Hooks")
    print("="*60)
    
    async with OllamaClient() as ollama:
        state = StateManager()
        orchestrator = Orchestrator(ollama=ollama, state=state)
        
        # Custom logging middleware
        async def log_start(iteration, tool, action):
            print(f"  ▶️  [{iteration}] Starting: {tool}/{action}")
        
        async def log_complete(result):
            status = "✅" if result["success"] else "❌"
            print(f"  {status} [{result['iteration']}] {result['tool']}/{result['action']} ({result['duration']:.2f}s)")
        
        async def log_error(iteration, tool, action, error):
            print(f"  ⚠️  [{iteration}] Error in {tool}/{action}: {error[:50]}...")
        
        # Register hooks
        orchestrator.add_before_action_hook(log_start)
        orchestrator.add_after_action_hook(log_complete)
        orchestrator.add_on_error_hook(log_error)
        
        print("\n1. Middleware hooks registered")
        print("   - before_action_hook: Log start")
        print("   - after_action_hook: Log completion")
        print("   - on_error_hook: Log errors")
        
        # Run iterations with logging
        print("\n2. Running 2 iterations with logging:")
        for i in range(2):
            should_continue = await orchestrator.run_iteration()
            if not should_continue:
                print("   Loop ended")
                break
        
        # Final metrics
        print("\n3. Final metrics:")
        metrics = orchestrator.get_metrics()
        print(f"   Total actions: {metrics['total_actions']}")
        print(f"   Successful: {metrics['successful_actions']}")
        print(f"   Failed: {metrics['failed_actions']}")
        print(f"   Total time: {metrics['total_time']:.2f}s")


async def example_5_monitoring():
    """Example 5: Monitoring and metrics."""
    print("\n" + "="*60)
    print("EXAMPLE 5: Monitoring & Metrics")
    print("="*60)
    
    async with OllamaClient() as ollama:
        state = StateManager()
        orchestrator = Orchestrator(ollama=ollama, state=state)
        
        print("\n1. Ollama metrics:")
        ollama_metrics = ollama.get_metrics()
        print(f"   Total calls: {ollama_metrics['total_calls']}")
        print(f"   Total tokens: {ollama_metrics['total_tokens']}")
        print(f"   Total time: {ollama_metrics['total_time']:.2f}s")
        print(f"   Failed calls: {ollama_metrics['failed_calls']}")
        
        print("\n2. Orchestrator metrics:")
        orch_metrics = orchestrator.get_metrics()
        print(f"   Total actions: {orch_metrics['total_actions']}")
        print(f"   Successful: {orch_metrics['successful_actions']}")
        print(f"   Failed: {orch_metrics['failed_actions']}")
        
        print("\n3. State metrics:")
        state_metrics = await state.get_metrics()
        print(f"   Iterations recorded: {state_metrics['iterations']}")
        print(f"   Progress file size: {state_metrics['progress_size']} bytes")
        print(f"   Project completed: {state_metrics['completed']}")


async def example_6_custom_workflow():
    """Example 6: Custom workflow combining tools."""
    print("\n" + "="*60)
    print("EXAMPLE 6: Custom Workflow")
    print("="*60)
    
    bash = BashTool()
    file_tool = FileTool()
    
    print("\n1. Creating a Python script:")
    script_content = '''#!/usr/bin/env python3
"""Auto-generated test script."""
import sys
print("AI Jail v2.0 says: Hello, World!")
sys.exit(0)
'''
    
    result = await file_tool.execute(
        action="write",
        path="example_script.py",
        content=script_content
    )
    print(f"   ✅ Script created: {result.output}")
    
    print("\n2. Running the script:")
    result = await bash.execute(command="python example_script.py")
    if result.success:
        print(f"   ✅ Output: {result.output}")
    else:
        print(f"   ❌ Error: {result.error}")
    
    print("\n3. Cleaning up:")
    result = await bash.execute(command="rm example_script.py")
    print(f"   ✅ Removed: {result.success}")


async def main():
    """Run all examples."""
    print("\n")
    print("╔════════════════════════════════════════════════════════╗")
    print("║     AI Jail v2.0 - Async Agent Usage Examples         ║")
    print("╚════════════════════════════════════════════════════════╝")
    
    # Run examples
    try:
        await example_1_basic_tools()
        await example_2_state_management()
        await example_3_orchestrator_simple()
        await example_4_orchestrator_with_middleware()
        await example_5_monitoring()
        await example_6_custom_workflow()
        
        print("\n" + "="*60)
        print("✅ All examples completed successfully!")
        print("="*60)
        print("\n📚 Next steps:")
        print("   1. Read README_V2.md for complete documentation")
        print("   2. Explore FastAPI docs: python -m agent.main")
        print("   3. Check QUICKSTART_V2.md for quick reference")
        print("   4. Review MIGRATION_V1_TO_V2.md for upgrade guide")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    # Run async main
    asyncio.run(main())
