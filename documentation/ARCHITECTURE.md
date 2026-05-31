# AI Jail Agent v2.0 - Architecture Documentation

## System Overview

AI Jail Agent v2.0 is an autonomous software development system that uses local large language models (via Ollama) to automatically develop software projects following Test-Driven Development (TDD) principles.

### Core Philosophy
- **Autonomy:** Agent operates independently once given requirements
- **Isolation:** Complete containerization for security (AI Jail)
- **Quality:** Mandatory test coverage and code quality checks
- **Local:** Uses local LLM inference for privacy and control

---

## Architecture Layers

### 1. Infrastructure Layer (Docker)

#### Container Services
```
┌─────────────────────────────────────────────────┐
│         Docker Network (ai-jail-network)        │
├─────────────────────────────────────────────────┤
│                                                 │
│  ┌──────────────┐  ┌──────────────┐  ┌──────┐ │
│  │  Ollama      │  │  Agent       │  │ Web  │ │
│  │  Service     │  │  Service     │  │ UI   │ │
│  │              │  │              │  │      │ │
│  │ Port: 11434  │  │ Port: 5000   │  │ Port │ │
│  │ (internal)   │  │ (internal)   │  │ 8000 │ │
│  └──────────────┘  └──────────────┘  └──────┘ │
│        ▲                  │                │   │
│        └──────────────────┼────────────────┘   │
│         Shared Network (internal)              │
└─────────────────────────────────────────────────┘
         │
         ▼
    Host Volume
    /workspace
```

#### Security Features
- Non-root user in container (uid 1000)
- Read-only filesystem (except /tmp and /workspace)
- Dropped capabilities (--cap-drop=ALL)
- Resource limits (CPU, memory)
- Network isolation (bridge network only)

### 2. Application Layer (Agent Logic)

```
┌────────────────────────────────────────────┐
│         Orchestrator (Main Loop)           │
├────────────────────────────────────────────┤
│                                            │
│  ┌────────────┐      ┌────────────┐      │
│  │ State      │──▶   │ Decision   │      │
│  │ Manager    │      │ Engine     │      │
│  └────────────┘      └────────────┘      │
│       ▲                     │             │
│       │                     ▼             │
│       │              ┌────────────┐      │
│       │              │   Ollama   │      │
│       │              │   Client   │      │
│       │              └────────────┘      │
│       │                     │             │
│       └─────────────────────┤             │
│                             │             │
│  ┌──────────────────────────▼─────────┐  │
│  │         Action Executor             │  │
│  │  ┌─────────┐ ┌─────────┐ ┌───────┐ │  │
│  │  │ File    │ │ Bash    │ │Search │ │  │
│  │  │ Tool    │ │ Tool    │ │ Tool  │ │  │
│  │  └─────────┘ └─────────┘ └───────┘ │  │
│  │  ┌─────────┐ ┌─────────┐          │  │
│  │  │ Task    │ │ Todo    │          │  │
│  │  │ Tool    │ │ Tool    │          │  │
│  │  └─────────┘ └─────────┘          │  │
│  └──────────────────────────────────────┘  │
│       ▲                                     │
│       │                                     │
│       └─────────────────────────────────────┘
│             (Tool Results)
└────────────────────────────────────────────┘
```

---

## Core Components

### 1. StateManager (`agent/state.py`)

**Responsibility:** Manage project state and progress

**Key Methods:**
```python
async def read_progress() -> str
async def read_reference() -> str
async def append_action(iteration, action, status, details)
async def mark_complete() -> bool
```

**Data Flow:**
```
PROJECT_REFERENCE.md ──┐
                       ├──▶ StateManager ──▶ PROGRESS.md
Internal State        ─┘
```

### 2. OllamaClient (`agent/ollama_client.py`)

**Responsibility:** Async communication with Ollama LLM server

**Features:**
- Async HTTP client (aiohttp)
- Retry logic with exponential backoff
- Metrics collection
- Session management
- Temperature/token control

**Key Methods:**
```python
async def generate(messages: list, system: str, ...) -> str
async def check_availability() -> bool
```

### 3. Orchestrator (`agent/orchestrator.py`)

**Responsibility:** Main control loop and decision-making

**Loop Structure:**
```
1. Read State (PROGRESS.md)
2. Read Reference (PROJECT_REFERENCE.md)
3. Consult Ollama for next action
4. Execute action via Tools
5. Record result in PROGRESS.md
6. Check completion condition
7. Repeat (until completion or max iterations)
```

**Key Methods:**
```python
async def decide_next_action() -> Dict
async def execute_action(action: Dict) -> ToolResult
async def run_iteration() -> bool
async def run(max_iterations: int) -> None
```

### 4. Tools (`agent/tools/`)

**Base Class Hierarchy:**
```python
BaseTool (Abstract)
├── BashTool
├── FileTool
├── SearchTool
├── TaskTool
└── TodoTool
```

**Tool Interface:**
```python
class BaseTool(ABC):
    async def execute(self, **kwargs) -> ToolResult
    
class ToolResult:
    success: bool
    output: str
    error: Optional[str]
    metadata: Dict
```

#### BashTool
- Executes shell commands
- Security restrictions (forbidden patterns)
- Timeout handling
- Output capture

#### FileTool
- Create/read/write/delete files
- Path safety checks
- Large file handling

#### SearchTool
- Find files by pattern
- Search text in files
- Regex pattern matching

#### TaskTool & TodoTool
- Manage task lists
- Persistent JSON storage
- CRUD operations

### 5. FastAPI Web Interface (`agent/main.py`)

**Services:**
- HTTP REST API
- WebSocket for real-time updates
- Static file serving (dashboard)
- API documentation

**Key Endpoints:**
```
GET    /              → HTML Dashboard
GET    /health        → Health check
GET    /status        → Agent status
GET    /progress      → Project progress
GET    /metrics       → Detailed metrics
POST   /iterate       → Run one iteration
POST   /execute       → Execute action
POST   /complete      → Mark complete
GET    /docs          → API documentation (Swagger)
```

---

## Execution Flow

### Single Iteration Workflow

```
┌─────────────────────────────────────────┐
│   Iteration Start                       │
└──────────────┬──────────────────────────┘
               │
               ▼
┌──────────────────────────────────────────┐
│ 1. Read Current State                   │
│    - PROGRESS.md (iteration history)    │
│    - PROJECT_REFERENCE.md (requirements)│
└──────────────┬──────────────────────────┘
               │
               ▼
┌──────────────────────────────────────────┐
│ 2. Ask Ollama "What's next?"            │
│    Input: Current state + context       │
│    Output: JSON with action plan        │
└──────────────┬──────────────────────────┘
               │
               ▼
┌──────────────────────────────────────────┐
│ 3. Parse and Validate Action            │
│    Check: tool, action, params valid?   │
│    Retry if invalid JSON response       │
└──────────────┬──────────────────────────┘
               │
               ▼
┌──────────────────────────────────────────┐
│ 4. Execute Action                       │
│    - FileTool: create/edit code         │
│    - BashTool: run tests, install       │
│    - SearchTool: find patterns          │
│    - TaskTool/TodoTool: manage tasks    │
└──────────────┬──────────────────────────┘
               │
               ▼
┌──────────────────────────────────────────┐
│ 5. Capture Results                      │
│    - stdout/stderr                      │
│    - Return code                        │
│    - File content changes               │
└──────────────┬──────────────────────────┘
               │
               ▼
┌──────────────────────────────────────────┐
│ 6. Update PROGRESS.md                   │
│    - Iteration number                   │
│    - Timestamp                          │
│    - Action taken                       │
│    - Result status                      │
│    - Error details (if any)             │
└──────────────┬──────────────────────────┘
               │
               ▼
┌──────────────────────────────────────────┐
│ 7. Check Completion Conditions          │
│    - Completion token found?            │
│    - Max iterations reached?            │
│    - Explicit completion flag?          │
└──────────────┬──────────────────────────┘
               │
        ┌──────┴──────┐
        │             │
      YES            NO
        │             │
        ▼             ▼
    COMPLETE    Continue (Next Iteration)
```

---

## State Management

### File Structure
```
Workspace/
├── PROJECT_REFERENCE.md      # User input - project goals
├── PROGRESS.md               # Agent output - iteration log
├── logs/
│   └── agent_YYYYMMDD.log   # Detailed logs
├── reports/
│   ├── REPORT_001.md        # Iteration summaries
│   ├── REPORT_002.md        # (every N iterations)
│   └── ...
└── app-output/              # Generated code and files
    └── [project files]
```

### State Format (PROGRESS.md)

```markdown
# Project Progress
Generated: 2026-05-15T10:30:00

## Objective
[from PROJECT_REFERENCE.md]

## Action History
| Iteration | Timestamp | Action | Status | Details |
|-----------|-----------|--------|--------|---------|
| 1 | 2026-05-15 10:30:15 | criar_arquivo | OK | Created src/__init__.py |
| 2 | 2026-05-15 10:30:45 | executar_comando | OK | Ran pytest (passed) |
...

<promise>COMPLETE</promise>
```

### Decision Prompt Template

```
System: You are an autonomous developer...

Context:
- Current progress: [last 50 lines of PROGRESS.md]
- Project reference: [PROJECT_REFERENCE.md excerpt]
- Tools available: file, bash, search, task, todo

Question: What is the next action to take?
Response format: {"tool": "...", "action": "...", "params": {...}}
```

---

## TDD Implementation

### Test-First Workflow

The agent follows this pattern for each feature:

```
1. WRITE TEST
   └─ Creates test_*.py with failing test
   └─ Verifies test fails (RED phase)

2. MINIMAL IMPLEMENTATION  
   └─ Writes minimum code to pass test
   └─ Makes test pass (GREEN phase)

3. REFACTOR
   └─ Improves code quality
   └─ Ensures test still passes
   └─ Runs full test suite

4. NEXT FEATURE
   └─ Repeat from step 1
```

### Example TDD Cycle

```
Iteration 5:
  • Prompt Ollama to write test for AsyncQueue
  • BashTool creates tests/test_queue.py
  • BashTool runs pytest (fails as expected)
  
Iteration 6:
  • Ollama decides to implement AsyncQueue
  • FileTool creates src/queue.py with minimal code
  • BashTool runs pytest (passes!)
  
Iteration 7:
  • Ollama refactors code for performance
  • FileTool updates src/queue.py
  • BashTool runs all tests + linting
```

---

## Concurrency & Async Design

### Async Patterns Used

```python
# 1. Concurrent Tool Execution
async with asyncio.TaskGroup() as tg:
    tg.create_task(tool1.execute(...))
    tg.create_task(tool2.execute(...))

# 2. Async File I/O
def _read():
    return open(path).read()
content = await asyncio.to_thread(_read)

# 3. Timeout Handling
try:
    result = await asyncio.wait_for(operation, timeout=30)
except asyncio.TimeoutError:
    # handle timeout
```

### Benefits
- Non-blocking I/O
- Responsive web interface
- Parallel tool execution
- Better resource utilization

---

## Error Handling & Recovery

### Error Categories

```
1. Tool Execution Errors
   └─ Caught, logged, and retried
   └─ Ollama consulted for recovery

2. LLM Response Errors
   └─ Invalid JSON/output
   └─ Retry with exponential backoff
   └─ Max 3 retries before fail

3. State Management Errors
   └─ Caught during read/write
   └─ Logged in detail
   └─ Doesn't stop agent

4. Container/System Errors
   └─ Bubble up for inspection
   └─ Logged with full stack trace
```

### Recovery Strategy

```
Tool Execution Fails
    ↓
Log error details
    ↓
Ask Ollama for correction
    ↓
Apply suggestion
    ↓
Retry operation
```

---

## Performance Considerations

### Optimization Strategies

1. **Prompt Size Management**
   - Truncate old history (last 3000 chars of progress)
   - Focus on recent context

2. **Token Optimization**
   - Adjust max_tokens based on action type
   - Cache common responses

3. **Parallel Execution**
   - Tools can run concurrently
   - Non-blocking I/O throughout

4. **Smart Caching**
   - Cache recent model responses
   - Avoid redundant queries

### Performance Metrics

- **Average iteration time:** 5-30 seconds
- **API response time:** <100ms
- **Tool execution:** <5 seconds (typical)
- **Model inference:** 10-30 seconds

---

## Security Model

### Isolation Layers

```
Layer 1: Container Runtime
  ├─ No root access
  ├─ Dropped capabilities
  └─ Resource limits

Layer 2: Tool Restrictions  
  ├─ BashTool: Forbidden patterns blocked
  ├─ FileTool: Path confined to workspace
  └─ SearchTool: Limited results

Layer 3: Network Security
  ├─ Bridge network only
  ├─ No host network access
  └─ Internal service communication only

Layer 4: User Privilege
  ├─ User ID 1000 (non-root)
  ├─ No sudo access
  └─ Limited file permissions
```

### Attack Prevention

- **Shell injection:** Command validation
- **Path traversal:** Realpath validation
- **Resource exhaustion:** Timeouts and limits
- **Unauthorized file access:** Permission checks

---

## Monitoring & Observability

### Logging Strategy

```
logs/
├── agent_20260515.log      # All agent output
└── Format: [TIMESTAMP] [LEVEL] [COMPONENT] Message
```

### Metrics Collection

```python
# Orchestrator Metrics
- total_actions: int
- successful_actions: int
- failed_actions: int
- total_time: float

# Ollama Metrics
- total_calls: int
- total_tokens: int
- total_time: float
- failed_calls: int
```

### Dashboard Updates

```
Auto-refresh every 2 seconds
├─ Current iteration
├─ Completion percentage
├─ Success rate
├─ Metrics
└─ Live logs
```

---

## Extensibility

### Adding New Tools

```python
# 1. Create tool class
class CustomTool(BaseTool):
    name = "custom"
    description = "My custom tool"
    parameters_schema = { ... }
    
    async def execute(self, **kwargs) -> ToolResult:
        # Implementation
        return ToolResult(...)

# 2. Register in orchestrator
self.tools["custom"] = CustomTool()

# 3. Agent can now use it
# Response: {"tool": "custom", "action": "...", "params": {...}}
```

### Adding New Models

```python
# Update environment variable
OLLAMA_MODEL="mistral:latest"

# Or in docker-compose.yml
environment:
  OLLAMA_MODEL: "dolphin-mixtral:latest"
```

---

## Deployment Considerations

### Production Requirements

- 8GB+ RAM (for Ollama model)
- 20GB+ disk (for model and logs)
- Docker and Docker Compose
- Internet access (for initial setup)

### Scaling

- Single container model (current)
- Could scale to:
  - Multiple agent instances
  - Load balancing (nginx)
  - Distributed task queue
  - Centralized state store

### Monitoring in Production

```bash
# Container health checks
docker-compose ps

# Service logs
docker-compose logs -f agent

# Resource usage
docker stats

# API health
curl http://localhost:8000/health
```

---

## Testing Architecture

### Test Organization

```
tests/
├── conftest.py          # Shared fixtures
├── test_tools.py        # Tool unit tests
├── test_integration.py  # End-to-end tests
└── test_state.py        # State management tests
```

### Test Fixtures

```python
@pytest.fixture
async def orchestrator():
    # Provides configured Orchestrator instance
    
@pytest.fixture
async def mock_ollama_client():
    # Provides mock Ollama client
```

---

## Documentation Map

```
📖 Documentation Structure:

README.md
├─ Complete user guide
├─ Features overview
└─ Troubleshooting

QUICKSTART.md
├─ 30-second setup
└─ Basic usage

SETUP_SUMMARY.md
├─ Complete checklist
├─ File structure
└─ Configuration

ARCHITECTURE.md (this file)
├─ System design
├─ Component details
└─ Workflows

PROJECT_REFERENCE_EXAMPLE.md
├─ Detailed example
└─ TDD instructions
```

---

## Conclusion

AI Jail Agent v2.0 is a complete autonomous development system with:

✅ **Security** - Containerized, isolated execution  
✅ **Quality** - Mandatory TDD and testing  
✅ **Autonomy** - Runs without human intervention  
✅ **Observability** - Complete logging and monitoring  
✅ **Extensibility** - Easy to add new tools and models  

For more information, see README.md, QUICKSTART.md, or SETUP_SUMMARY.md

---

**Document Version:** 2.0.0  
**Last Updated:** 2026-05-15  
**Status:** Complete
