# AI Jail Agent v2.0 - Async Architecture Guide

## 🎯 Overview

AI Jail v2.0 is a complete rewrite with focus on:
- **Async-first**: Non-blocking I/O with `asyncio` and `aiohttp`
- **Low-memory**: Streaming responses, minimal state retention
- **Modular tools**: Pluggable tool system with middleware support
- **FastAPI gateway**: REST API for integration and monitoring
- **Ralph Loop**: Autonomous decision-making with Ollama

## 📁 Directory Structure

```
agent/
├── __init__.py              # Package initialization
├── main.py                  # FastAPI application
├── orchestrator.py          # Ralph Loop orchestrator
├── ollama_client.py         # Async Ollama client (aiohttp)
├── state.py                 # Progress/state management
└── tools/
    ├── __init__.py
    ├── base.py              # BaseTool abstract class
    ├── bash.py              # Shell command execution
    ├── file.py              # File operations (read/write/search)
    ├── search.py            # Pattern and text search
    ├── task.py              # Task management
    └── todo.py              # Todo list management
```

## 🔧 Installation

### 1. Install Dependencies

```bash
cd /home/morpho/Documentos/Hypercoding
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Or use the startup script:

```bash
chmod +x run_v2.sh
./run_v2.sh
```

### 2. Configure Ollama

```bash
# Install Ollama
curl -fsSL https://ollama.ai/install.sh | sh

# Start Ollama server
ollama serve

# In another terminal, download model
ollama pull deepseek-coder:latest
```

## 🚀 Quick Start

### Using FastAPI Server (Recommended)

```bash
# Activate venv
source venv/bin/activate

# Start FastAPI server
python -m agent.main
# Server will be at http://localhost:8000
```

### Using CLI (From existing agente.py)

```bash
# Run the legacy synchronous agent
python agente.py
```

## 📡 FastAPI Endpoints

The new v2.0 provides a REST API:

### Health & Status

```bash
# Health check
curl http://localhost:8000/health

# Get full status
curl http://localhost:8000/status

# Get metrics
curl http://localhost:8000/metrics
```

### Execute Actions

```bash
# Execute a bash command
curl -X POST http://localhost:8000/execute \
  -H "Content-Type: application/json" \
  -d '{
    "tool": "bash",
    "action": "run",
    "params": {"command": "python test.py"}
  }'

# Read a file
curl -X POST http://localhost:8000/execute \
  -H "Content-Type: application/json" \
  -d '{
    "tool": "file",
    "action": "read",
    "params": {"path": "README.md"}
  }'

# Search for files
curl -X POST http://localhost:8000/execute \
  -H "Content-Type: application/json" \
  -d '{
    "tool": "search",
    "action": "file",
    "params": {"query": "*.py", "max_results": 10}
  }'
```

### Control Loop

```bash
# Run a single iteration
curl -X POST http://localhost:8000/iterate

# Run continuous (background)
curl -X POST "http://localhost:8000/run-continuous?max_iterations=50"

# Mark complete
curl -X POST http://localhost:8000/complete
```

## 🛠️ Available Tools

### 1. BashTool

Execute shell commands safely with timeouts and resource limits.

```python
result = await bash_tool.execute(
    command="pip install numpy",
    timeout=60,
    workdir="."
)
```

**Security Features:**
- Forbidden patterns blocking (rm -rf /, etc.)
- Timeout protection
- Output truncation (2KB default)

### 2. FileTool

Read, write, and manage files asynchronously.

```python
# Read file
result = await file_tool.execute(
    action="read",
    path="config.py"
)

# Write file
result = await file_tool.execute(
    action="write",
    path="output.txt",
    content="Hello World"
)

# Check existence
result = await file_tool.execute(
    action="exists",
    path="data.json"
)
```

### 3. SearchTool

Find files and search text patterns efficiently.

```python
# Search for files
result = await search_tool.execute(
    type="file",
    query="*.py",
    path="src",
    max_results=20
)

# Search text in files
result = await search_tool.execute(
    type="text",
    query="import numpy",
    path=".",
    max_results=10
)

# Regex search
result = await search_tool.execute(
    type="regex",
    query=r"def\s+\w+\(",
    path="src"
)
```

### 4. TaskTool

Manage project tasks and goals.

```python
# Create task
result = await task_tool.execute(
    action="create",
    title="Implement feature X",
    description="Add new API endpoint",
    priority="high"
)

# List tasks
result = await task_tool.execute(action="list")

# Mark done
result = await task_tool.execute(
    action="mark_done",
    task_id="1"
)
```

### 5. TodoTool

Simple todo/checklist management.

```python
# Add todo
result = await todo_tool.execute(
    action="add",
    item="Update documentation"
)

# Check off todo
result = await todo_tool.execute(
    action="check",
    item_id=1
)

# List todos
result = await todo_tool.execute(action="list")
```

## 🔄 Orchestrator & Ralph Loop

The Orchestrator implements the autonomous loop:

```python
async def main():
    async with OllamaClient() as ollama:
        state = StateManager()
        orchestrator = Orchestrator(ollama=ollama, state=state)
        
        # Add middleware hooks
        async def log_action(iteration, tool, action):
            print(f"Iteration {iteration}: {tool}/{action}")
        
        orchestrator.add_before_action_hook(log_action)
        
        # Run loop
        result = await orchestrator.run(max_iterations=100)
        print(result)
```

## 📊 Metrics & Monitoring

The system tracks:

- **Orchestrator**: Total actions, successes/failures, timing
- **Ollama**: API calls, tokens generated, inference time
- **State**: Iterations completed, project completion status

Access via:
```bash
curl http://localhost:8000/metrics
```

## 🔐 Memory Optimization

### Key Strategies:

1. **Streaming responses**: Don't load entire files into memory
2. **Output truncation**: Limit bash/file output to 2KB
3. **Async I/O**: Non-blocking operations free up resources
4. **Progress truncation**: Keep only recent PROGRESS.md history
5. **Context windows**: Use appropriate Ollama num_ctx values

### RAM-Optimized Settings:

```env
# For 6GB RAM (single 1.3B model)
OLLAMA_MODEL_MAIN=deepseek-coder:1.3b
OLLAMA_NUM_CTX_MAIN=2048

# For 12GB RAM (6.7B model with Q4 quantization)
OLLAMA_MODEL_MAIN=deepseek-coder:6.7b
OLLAMA_NUM_CTX_MAIN=4096
```

## 🚨 Error Handling

All tools return a `ToolResult` with:
- `success`: Boolean status
- `output`: Result or success message
- `error`: Error message if failed
- `metadata`: Additional info (return codes, etc.)

Example:
```python
result = await bash_tool.execute(command="invalid_cmd")
print(result.success)  # False
print(result.error)    # Error details
```

## 📝 Configuration

Edit `.env` or environment variables:

```bash
# Ollama
OLLAMA_URL=http://localhost:11434/api/chat
OLLAMA_MODEL_MAIN=deepseek-coder:latest
OLLAMA_TIMEOUT=180

# Loop
MAX_ITERATIONS=100
SLEEP_BETWEEN_ACTIONS=1.0

# FastAPI
FASTAPI_HOST=0.0.0.0
FASTAPI_PORT=8000
```

## 🧪 Testing Tools

Quick test of each tool:

```python
import asyncio
from agent.tools import BashTool, FileTool, SearchTool

async def test():
    bash = BashTool()
    result = await bash.execute(command="echo 'Hello'")
    print(result)

asyncio.run(test())
```

## 🔗 Integration Examples

### With Python Scripts

```python
import httpx

async with httpx.AsyncClient() as client:
    response = await client.post(
        "http://localhost:8000/execute",
        json={
            "tool": "bash",
            "action": "run",
            "params": {"command": "ls -la"}
        }
    )
    print(response.json())
```

### With JavaScript/Node.js

```javascript
const response = await fetch('http://localhost:8000/execute', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    tool: 'file',
    action: 'read',
    params: { path: 'README.md' }
  })
});
const data = await response.json();
console.log(data);
```

## 🐛 Troubleshooting

### Ollama Connection Failed

```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags

# Start Ollama
ollama serve

# Check logs
tail -f /var/log/ollama.log
```

### Memory Issues

1. Reduce `OLLAMA_NUM_CTX_MAIN` to 1024
2. Use smaller model: `deepseek-coder:1.3b`
3. Increase swap: `sudo fallocate -l 4G /swapfile`
4. Monitor with: `watch free -h`

### Slow Performance

1. Check Ollama GPU utilization: `nvidia-smi`
2. Reduce `MAX_ITERATIONS` for testing
3. Increase `SLEEP_BETWEEN_ACTIONS`
4. Check disk I/O: `iotop`

## 📚 Next Steps

1. **Review PROGRESS.md** for action history
2. **Check PROJECT_REFERENCE.md** for project goals
3. **Customize tools** in `agent/tools/` as needed
4. **Add middleware** for logging/monitoring
5. **Deploy** with Docker or systemd service

## 📖 Documentation

- `PROJECT_REFERENCE.md` - Project goals and context
- `DOCKER_SETUP.md` - Docker deployment
- `PROGRESS.md` - Action history and progress
- Agent source code: Well-commented Python modules

## 🤝 Contributing

To add a new tool:

1. Create `agent/tools/mytool.py`
2. Inherit from `BaseTool`
3. Implement `execute()` method
4. Add to `agent/tools/__init__.py`
5. Test with FastAPI endpoint

## 📄 License

AI Jail v2.0 - Autonomous development agent
Built with Python 3.13+, FastAPI, and Ollama
