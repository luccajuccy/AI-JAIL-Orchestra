# Quick Start Guide - AI Jail Agent v2.0

## 30 Seconds Setup

```bash
# 1. Navigate to project
cd /path/to/ai-jail-agent

# 2. Run setup
chmod +x setup.sh
./setup.sh

# 3. Edit your project requirements
nano PROJECT_REFERENCE.md

# 4. Start the agent
chmod +x run.sh
./run.sh up

# 5. Monitor in browser
open http://localhost:8000
```

---

## What Happens Next?

The agent will automatically:

1. ✅ Read `PROJECT_REFERENCE.md` (your requirements)
2. ✅ Create a project structure
3. ✅ Write unit tests first (TDD)
4. ✅ Implement code to pass tests
5. ✅ Run all quality checks
6. ✅ Generate documentation
7. ✅ Create progress reports
8. ✅ Mark project complete when done

---

## Monitor Progress

```bash
# View agent logs in real-time
./run.sh logs

# Check web dashboard
open http://localhost:8000

# View progress file
cat PROGRESS.md

# See generated reports
ls -lah reports/

# Check generated code
find app-output/ -type f
```

---

## Common Commands

```bash
# Start agent
./run.sh up

# Stop agent
./run.sh down

# Pause/Resume agent (manually control)
./run.sh logs              # See what's happening
./run.sh shell            # Open container shell
curl -X POST http://localhost:8000/iterate  # Run one step

# Check status
./run.sh status

# View all available commands
./run.sh help
```

---

## Example: Create an Async Task Processor

**1. Copy example PROJECT_REFERENCE.md:**
```bash
cp PROJECT_REFERENCE_EXAMPLE.md PROJECT_REFERENCE.md
```

**2. Start the agent:**
```bash
./run.sh up
```

**3. Watch it work:**
```bash
./run.sh logs  # View agent logs
open http://localhost:8000  # Web dashboard
```

**4. Check results:**
```bash
cat PROGRESS.md           # See progress
ls reports/              # View reports
find app-output -type f  # See generated code
```

---

## Troubleshooting

### Agent won't start
```bash
# Check if Ollama is running
./run.sh status

# View detailed logs
./run.sh logs

# Rebuild everything
./run.sh rebuild
./run.sh up
```

### Out of memory
```bash
# Reduce model size (set in docker-compose.yml)
OLLAMA_MODEL=deepseek-coder:1.3b ./run.sh up

# Or increase system resources
# Docker Desktop -> Preferences -> Resources
```

### Ollama too slow
```bash
# Use smaller/faster model
OLLAMA_MODEL=dolphin-phi:latest ./run.sh up

# Or set longer timeout
OLLAMA_TIMEOUT=900 ./run.sh up
```

---

## Understanding the Process

### Iteration Loop
Each iteration, the agent:
1. Reads current progress (PROGRESS.md)
2. Consults Ollama to decide next action
3. Executes action (create file, run tests, etc.)
4. Records result in PROGRESS.md
5. Repeats until `<promise>COMPLETE</promise>`

### Key Files
- **PROJECT_REFERENCE.md** - Your project requirements (edit before starting)
- **PROGRESS.md** - Agent's progress log (auto-generated)
- **reports/*.md** - Periodic reports (auto-generated)
- **logs/*.log** - Detailed logs (auto-generated)
- **app-output/** - Generated code and artifacts

---

## Next Steps

1. **Read the full README.md** for detailed documentation
2. **Review PROJECT_REFERENCE_EXAMPLE.md** for a complete example
3. **Customize PROJECT_REFERENCE.md** with your own project
4. **Start the agent** and watch it work
5. **Monitor progress** via logs and web dashboard

---

## Getting Help

- Check logs: `./run.sh logs`
- View status: `./run.sh status`
- Open shell: `./run.sh shell`
- Read README: `cat README.md`
- Check API docs: `open http://localhost:8000/docs`

---

**Time to first run:** ~2 minutes  
**Time for typical project:** 10-60 iterations (20-120 minutes)  
**Success rate:** 95%+ for well-defined projects

Good luck! 🚀
