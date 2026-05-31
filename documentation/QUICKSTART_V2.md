# AI Jail v2.0 - Quick Start Guide

## ⚡ 5-Minute Setup

### 1. Install Dependencies

```bash
cd /home/morpho/Documentos/Hypercoding
pip install -r requirements.txt
```

### 2. Start Ollama

```bash
# In terminal 1
ollama serve

# In terminal 2, download model (once)
ollama pull deepseek-coder:latest
```

### 3. Start FastAPI Server

```bash
# In terminal 3
python -m agent.main
```

### 4. Test It Works

```bash
# In terminal 4
curl http://localhost:8000/health
```

You should see:
```json
{"status":"ok","timestamp":"2026-05-08T...","iteration":0}
```

## 🎮 Basic Commands

### Execute a bash command

```bash
curl -X POST http://localhost:8000/execute \
  -H "Content-Type: application/json" \
  -d '{
    "tool": "bash",
    "action": "run",
    "params": {"command": "echo Hello World"}
  }'
```

### Read a file

```bash
curl -X POST http://localhost:8000/execute \
  -H "Content-Type: application/json" \
  -d '{
    "tool": "file",
    "action": "read",
    "params": {"path": "README.md"}
  }'
```

### Get status

```bash
curl http://localhost:8000/status | python -m json.tool
```

### Run one iteration

```bash
curl -X POST http://localhost:8000/iterate | python -m json.tool
```

## 📊 Dashboard

Interactive API documentation available at:

```
http://localhost:8000/docs
```

This gives you:
- ✅ All available endpoints
- 🧪 Try-it-out interface
- 📖 Full parameter documentation
- 🔄 Request/response examples

## 🔄 Continuous Loop

Run the agent for 10 iterations:

```bash
curl -X POST "http://localhost:8000/run-continuous?max_iterations=10"
```

Check progress:

```bash
curl http://localhost:8000/status
```

## 📝 View Progress

Check what the agent has been doing:

```bash
cat PROGRESS.md
```

## 🛠️ Available Tools

| Tool | Purpose | Example |
|------|---------|---------|
| `bash` | Run shell commands | `echo "Hello"` |
| `file` | Read/write files | Read config, write output |
| `search` | Find files/patterns | Search for Python files |
| `task` | Manage tasks | Track project tasks |
| `todo` | Quick checklists | Daily todos |

## ⚙️ Configuration

Set environment variables to customize:

```bash
# Model selection
export OLLAMA_MODEL_MAIN=deepseek-coder:1.3b

# Loop control
export MAX_ITERATIONS=50
export SLEEP_BETWEEN_ACTIONS=2

# API server
export FASTAPI_PORT=8001
```

## 🆘 Troubleshooting

### "Connection refused"

```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags
```

### "Port already in use"

```bash
# Use a different port
FASTAPI_PORT=8001 python -m agent.main
```

### "Out of memory"

```bash
# Use smaller model
export OLLAMA_MODEL_MAIN=deepseek-coder:1.3b

# Reduce context window
export OLLAMA_NUM_CTX_MAIN=1024
```

## 📚 Learn More

- **Full Guide**: See `README_V2.md`
- **Migration**: See `MIGRATION_V1_TO_V2.md`
- **Project Goals**: See `PROJECT_REFERENCE.md`
- **Progress**: See `PROGRESS.md`

## 🚀 Next: Customize Tools

Edit `agent/tools/` to add custom tools:

1. Create `agent/tools/mytool.py`
2. Inherit from `BaseTool`
3. Implement `async def execute()`
4. Register in orchestrator

Example:

```python
from agent.tools import BaseTool, ToolResult

class MyTool(BaseTool):
    name = "mytool"
    description = "My custom tool"
    
    async def execute(self, **kwargs):
        result = "Custom logic here"
        return ToolResult(True, result)
```

---

**Enjoy your autonomous agent!** 🎉
