# AI Jail Agent v2.0 - Autonomous Development Agent

> An autonomous software development agent that uses local LLMs (Ollama) to automatically write, test, and improve code following Test-Driven Development principles.

![Version](https://img.shields.io/badge/version-2.0.0-blue)
![Python](https://img.shields.io/badge/python-3.11+-green)
![License](https://img.shields.io/badge/license-MIT-green)

---

## 📋 Table of Contents

- [Quick Start](#-quick-start)
- [Features](#-features)
- [Architecture](#-architecture)
- [Installation](#-installation)
- [Usage](#-usage)
- [Configuration](#-configuration)
- [Monitoring](#-monitoring)
- [Development](#-development)
- [Troubleshooting](#-troubleshooting)

---

## 🚀 Quick Start

### 1. Prerequisites
- Docker & Docker Compose installed
- 8GB+ RAM available
- Arch Linux (or any Linux with Docker)

### 2. Setup
```bash
# Clone or navigate to the project
cd /path/to/ai-jail-agent

# Run setup script
chmod +x setup.sh
./setup.sh

# This will:
# - Check Docker installation
# - Create necessary directories
# - Build Docker images
# - Download Ollama model (if applicable)
```

### 3. Define Your Project
Edit `PROJECT_REFERENCE.md` with your project requirements:

```markdown
# Objective
Build a Python async task processor library

# Requirements
- Async task queue with concurrency limits
- Exponential backoff retry mechanism
- Real-time monitoring and metrics
- 90%+ code coverage
```

### 4. Start the Agent
```bash
chmod +x run.sh
./run.sh up
```

### 5. Monitor Progress
```bash
# Web Interface
open http://localhost:8000

# View logs
./run.sh logs

# Check status
./run.sh status
```

### 6. Wait for Completion
The agent will automatically:
- Analyze requirements
- Create project structure
- Write tests (TDD)
- Implement features
- Run quality checks
- Generate reports

---

## ✨ Features

### Core Capabilities
- ✅ **Autonomous Development** - Reads objectives, plans, writes code
- ✅ **Test-Driven Development** - Strictly follows TDD methodology
- ✅ **Error Recovery** - Automatically debugs and fixes issues
- ✅ **Code Generation** - Creates production-ready Python code
- ✅ **Quality Assurance** - Linting, type checking, test coverage
- ✅ **Documentation** - Generates documentation automatically

### Tools Available
- **FileTool** - Create, read, write, delete files
- **BashTool** - Execute shell commands, install packages
- **SearchTool** - Find files and text patterns
- **TaskTool** - Manage project tasks
- **TodoTool** - Track todo items

### Integration
- 🤖 **Ollama** - Local LLM inference (deepseek-coder)
- 🐳 **Docker** - Complete isolation (AI Jail)
- ⚡ **FastAPI** - REST API for control
- 📊 **Monitoring** - Real-time metrics and logs

---

## 🏗️ Architecture

### System Design

```
┌─────────────────────────────────────────────────────┐
│                  HOST MACHINE                        │
│               (Arch Linux + Docker)                  │
└─────────────────────────────────────────────────────┘
                        │
         ┌──────────────┼──────────────┐
         │              │              │
    ┌────▼──┐    ┌─────▼────┐   ┌────▼──┐
    │ Ollama│    │   Agent  │   │  Web  │
    │Service│    │ Container│   │Server │
    └───────┘    └──────────┘   └───────┘
         │              │              │
         └──────────────┼──────────────┘
         Docker Compose Network
```

### Services

#### 1. Ollama Service
- **Image:** ollama/ollama:latest
- **Purpose:** Run local LLM inference
- **Model:** deepseek-coder:1.3b
- **Port:** 11434 (internal)

#### 2. Agent Service
- **Type:** Python application
- **Purpose:** Run autonomous development loop
- **Tools:** File, Bash, Search, Task, Todo
- **Volumes:** /workspace (project code)

#### 3. Web Service
- **Framework:** FastAPI
- **Purpose:** Monitor and control agent
- **Port:** 8000 (external)
- **Features:** Status, logs, metrics, control

### State Management

```
PROJECT_REFERENCE.md  ←  User defines objective
         ↓
    Agent Loop
         ↓
   PROGRESS.md  ←  Agent updates progress
         ↓
    reports/*.md  ←  Generated reports
         ↓
logs/*.log  ←  Detailed logs
```

---

## 💾 Installation

### Option 1: Using setup.sh (Recommended)
```bash
git clone <repo> ai-jail-agent
cd ai-jail-agent
chmod +x setup.sh
./setup.sh
```

### Option 2: Manual Installation
```bash
# 1. Check Docker
docker --version
docker-compose --version

# 2. Build images
docker-compose build

# 3. Create directories
mkdir -p logs reports app-data app-output

# 4. Create PROJECT_REFERENCE.md
echo "# Your Project" > PROJECT_REFERENCE.md
```

### Requirements
- Docker 20.10+
- Docker Compose 1.29+
- 8GB RAM (4GB min for Ollama)
- 10GB disk space (for models)

---

## 🎯 Usage

### Basic Workflow

#### 1. Define Project
```bash
# Edit PROJECT_REFERENCE.md
nano PROJECT_REFERENCE.md

# Content should include:
# - Objective: Clear goal
# - Requirements: Specific needs
# - Architecture: Design decisions
# - Testing: TDD guidelines
```

#### 2. Start Agent
```bash
./run.sh up

# Agent will:
# 1. Read PROJECT_REFERENCE.md
# 2. Analyze requirements
# 3. Create project structure
# 4. Start development loop
```

#### 3. Monitor Progress
```bash
# Check status
./run.sh status

# View logs
./run.sh logs

# See web interface
curl http://localhost:8000/status | jq
```

#### 4. Control Agent
```bash
# Run single iteration
curl -X POST http://localhost:8000/iterate

# Mark complete
curl -X POST http://localhost:8000/complete

# Get metrics
curl http://localhost:8000/metrics | jq
```

#### 5. Review Results
```bash
# Check progress
cat PROGRESS.md

# View reports
ls -lah reports/

# Check final code
ls -lah app-output/
```

### Run Commands

```bash
# Start services
./run.sh up

# Stop services
./run.sh down

# Restart services
./run.sh restart

# View logs
./run.sh logs           # Agent logs
./run.sh logs-web      # Web interface logs
./run.sh logs-ollama   # Ollama logs

# Open shell in container
./run.sh shell

# Run tests
./run.sh test

# Rebuild images
./run.sh rebuild

# Check service status
./run.sh status

# Clean up everything
./run.sh clean

# Show help
./run.sh help
```

---

## ⚙️ Configuration

### Environment Variables

```bash
# Ollama Configuration
OLLAMA_URL="http://ollama:11434/api/generate"
OLLAMA_MODEL="deepseek-coder:1.3b"
OLLAMA_TIMEOUT="600"  # seconds

# Agent Configuration
MAX_ITERATIONS="100"
SLEEP_BETWEEN_ACTIONS="2.0"  # seconds
DEBUG="false"

# Logging
LOG_LEVEL="INFO"
```

### Set Variables in docker-compose.yml
```yaml
environment:
  OLLAMA_MODEL: "deepseek-coder:1.3b"
  MAX_ITERATIONS: "100"
  DEBUG: "false"
```

### Or via Command Line
```bash
MAX_ITERATIONS=50 DEBUG=true ./run.sh up
```

### Available Models
```bash
# Check available models on Ollama server
curl http://localhost:11434/api/tags

# Popular models for coding:
# - deepseek-coder:1.3b (fast, good)
# - deepseek-coder:6.7b (better quality)
# - dolphin-mixtral:latest (very capable)
```

---

## 📊 Monitoring

### Web Interface
Access at: http://localhost:8000

**Available Endpoints:**
- `/` - Dashboard (HTML)
- `/health` - Health check
- `/status` - Current status
- `/progress` - Project progress
- `/metrics` - Detailed metrics
- `/logs` - Recent logs
- `/docs` - API documentation (Swagger)
- `/redoc` - API documentation (ReDoc)

### API Endpoints

```bash
# Health check
curl http://localhost:8000/health

# Get status
curl http://localhost:8000/status | jq

# Get progress
curl http://localhost:8000/progress | jq

# Get metrics
curl http://localhost:8000/metrics | jq

# Run iteration
curl -X POST http://localhost:8000/iterate | jq

# Mark complete
curl -X POST http://localhost:8000/complete | jq
```

### Log Files

```bash
# View agent logs
tail -f logs/agent_*.log

# View all logs
tail -f logs/*.log

# Search logs
grep "ERROR" logs/agent_*.log
grep "COMPLETE" logs/agent_*.log
```

### Reports

```bash
# Generate intermediate report
curl -X POST http://localhost:8000/report

# View all reports
ls -lah reports/

# View latest report
cat reports/REPORT_*.md | tail -50
```

---

## 🧪 Development

### For Developers

#### Build from Source
```bash
# Install dependencies
pip install -r requirements.txt

# Run agent locally (without Docker)
python agente.py

# Run tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=agent --cov-report=html
```

#### Development Workflow
```bash
# 1. Make changes
vim agent/orchestrator.py

# 2. Run tests
pytest tests/ -v

# 3. Check types
mypy agent/ --strict

# 4. Format code
black agent/ tests/

# 5. Rebuild Docker
./run.sh rebuild

# 6. Test in container
./run.sh up
```

### Project Structure
```
.
├── agent/                      # Main agent code
│   ├── __init__.py
│   ├── main.py                 # FastAPI application
│   ├── orchestrator.py         # Main loop orchestrator
│   ├── state.py                # State management
│   ├── ollama_client.py        # Ollama API client
│   └── tools/                  # Tool implementations
│       ├── base.py
│       ├── bash.py
│       ├── file.py
│       ├── search.py
│       ├── task.py
│       └── todo.py
├── agente.py                   # Original agent (legacy)
├── tests/                      # Test suite
│   ├── test_orchestrator.py
│   ├── test_tools.py
│   └── ...
├── logs/                       # Agent logs
├── reports/                    # Generated reports
├── Dockerfile                  # Container definition
├── docker-compose.yml          # Multi-service setup
├── requirements.txt            # Python dependencies
├── setup.sh                    # Setup script
├── run.sh                      # Run script
└── README.md                   # This file
```

### Adding New Tools

```python
# tools/custom.py
from .base import BaseTool, ToolResult

class CustomTool(BaseTool):
    name = "custom"
    description = "Custom tool for X"
    
    async def execute(self, **kwargs) -> ToolResult:
        # Implementation
        return ToolResult(
            success=True,
            output="Result",
            error=None
        )

# Register in orchestrator
tools["custom"] = CustomTool()
```

---

## 🐛 Troubleshooting

### Common Issues

#### 1. Ollama Not Responding
```bash
# Check if Ollama service is running
./run.sh status

# View Ollama logs
./run.sh logs-ollama

# Restart Ollama
docker-compose restart ollama

# Pull model manually
docker-compose exec ollama ollama pull deepseek-coder:1.3b
```

#### 2. Agent Not Starting
```bash
# Check logs
./run.sh logs

# Check PROJECT_REFERENCE.md
cat PROJECT_REFERENCE.md

# Verify Docker setup
docker ps -a

# Rebuild everything
./run.sh rebuild
./run.sh up
```

#### 3. Out of Memory
```bash
# Check system resources
free -h
docker stats

# Reduce concurrency
OLLAMA_TIMEOUT=300 ./run.sh up

# Use smaller model
OLLAMA_MODEL=deepseek-coder:1.3b ./run.sh up
```

#### 4. Connection Refused
```bash
# Check if services started
./run.sh status

# Wait for services to be ready
sleep 30

# Check connectivity
curl http://localhost:8000/health
curl http://localhost:11434/api/tags
```

### Debug Mode

```bash
# Enable debug logging
DEBUG=true ./run.sh up

# View detailed logs
./run.sh logs | grep -i "debug"

# Check environment
docker-compose exec agent env | grep -i "debug"
```

### Performance Optimization

```bash
# Check resource usage
docker stats

# Reduce polling interval
SLEEP_BETWEEN_ACTIONS=1.0 ./run.sh up

# Increase timeouts for slow systems
OLLAMA_TIMEOUT=900 ./run.sh up

# Limit iterations for testing
MAX_ITERATIONS=10 ./run.sh up
```

---

## 📖 Examples

### Example 1: Simple Script Generation
**PROJECT_REFERENCE.md:**
```markdown
# Objective
Create a Python script that fetches weather data from an API

# Requirements
- Use requests library
- Parse JSON response
- Handle errors gracefully
```

**Result:** Agent creates weather.py with full tests

### Example 2: Library Development
**PROJECT_REFERENCE.md:**
```markdown
# Objective
Build an async task processor library

# Requirements
- AsyncTaskQueue class
- Exponential backoff retry
- Prometheus metrics
- 90%+ test coverage
```

**Result:** Production-ready library with 100+ tests

### Example 3: API Server
**PROJECT_REFERENCE.md:**
```markdown
# Objective
Create a REST API for todo management

# Requirements
- FastAPI framework
- PostgreSQL database
- JWT authentication
- OpenAPI documentation
```

**Result:** Full-featured API server with tests

---

## 🔗 Related Resources

- [Ollama Documentation](https://ollama.ai)
- [DeepSeek Coder](https://github.com/deepseek-ai/deepseek-coder)
- [FastAPI](https://fastapi.tiangolo.com)
- [AsyncIO](https://docs.python.org/3/library/asyncio.html)
- [Pytest](https://pytest.org)

---

## 📝 License

MIT License - See LICENSE file for details

---

## 🤝 Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Submit a pull request

---

## 📞 Support

For issues and questions:
- Check [TROUBLESHOOTING](#-troubleshooting)
- Review logs in `logs/`
- Check PROGRESS.md for agent status
- Open an issue on GitHub

---

## 🎯 Roadmap

- [ ] Web dashboard improvements
- [ ] Support for more LLM providers (llama.cpp, vLLM)
- [ ] GitHub integration
- [ ] Slack notifications
- [ ] Multi-project management
- [ ] Custom tool marketplace

---

**Version:** 2.0.0  
**Last Updated:** 2026-05-15  
**Status:** Production Ready
