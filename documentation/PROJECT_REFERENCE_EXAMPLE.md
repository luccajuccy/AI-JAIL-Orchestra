# Project Reference - Async Task Processor

**Last Updated:** 2026-05-15

## 📌 Project Overview

Build a Python library for async task processing with automatic retry logic and monitoring capabilities. This project serves as a demonstration of the AI Jail Agent's ability to implement a complete Python library using Test-Driven Development (TDD) principles.

---

## 🎯 Primary Objective

Create a production-ready **AsyncTaskProcessor** library that:
1. Processes tasks asynchronously with configurable concurrency
2. Implements exponential backoff retry logic
3. Provides real-time monitoring and metrics
4. Handles errors gracefully with dead-letter queues
5. Is fully tested (TDD) with 90%+ code coverage

---

## ✅ Success Criteria

All of these must be TRUE when the agent declares completion:

- [ ] Project structure created (src/, tests/, docs/)
- [ ] AsyncTaskQueue class fully implemented
- [ ] RetryMechanism with exponential backoff working
- [ ] Monitoring system tracking all metrics
- [ ] 100+ unit and integration tests written
- [ ] Code coverage >= 90%
- [ ] All tests passing
- [ ] No linting errors (black, pylint, mypy clean)
- [ ] Documentation complete
- [ ] Agent sets completion token: `<promise>COMPLETE</promise>`

---

## 🏗️ Architecture & Components

### Project Structure
```
async-task-processor/
├── src/
│   └── task_processor/
│       ├── __init__.py           # Package exports
│       ├── queue.py              # AsyncTaskQueue implementation
│       ├── retry.py              # Retry logic with backoff
│       ├── monitoring.py         # Metrics collection
│       ├── exceptions.py         # Custom exceptions
│       └── types.py              # Type definitions
├── tests/
│   ├── conftest.py               # Pytest fixtures
│   ├── test_queue.py             # Queue tests
│   ├── test_retry.py             # Retry tests
│   ├── test_monitoring.py        # Monitoring tests
│   └── test_integration.py       # Integration tests
├── docs/
│   ├── README.md                 # Usage guide
│   ├── API.md                    # API documentation
│   └── examples.md               # Code examples
├── setup.py                      # Package configuration
├── requirements.txt              # Dependencies
├── pytest.ini                    # Pytest configuration
└── .gitignore
```

### Technology Stack
- **Language:** Python 3.11+
- **Async:** asyncio
- **Testing:** pytest + pytest-asyncio
- **Coverage:** pytest-cov
- **Code Quality:** black, pylint, mypy
- **Documentation:** Markdown

---

## 🧪 Testing Strategy (STRICT TDD)

### Core TDD Principle
**Write test first → Implement → Refactor → Repeat**

NEVER implement code without corresponding test.

### Test Organization

#### Unit Tests
- **queue.py tests:** Test AsyncTaskQueue in isolation
  - Basic operations (add, process, get_stats)
  - Concurrency limits
  - Task ordering
  - Exception handling
  
- **retry.py tests:** Test retry logic
  - Exponential backoff calculation
  - Jitter prevention
  - Max retries enforcement
  - Dead-letter queue behavior

- **monitoring.py tests:** Test metrics
  - Counter accuracy
  - Statistics calculation
  - Prometheus export format
  - Reset functionality

#### Integration Tests
- Task end-to-end processing
- Retry with queue integration
- Monitoring during real operations
- Error scenarios

#### Minimum Test Requirements
```
Target: 100+ tests covering all features
Coverage: 90%+ branches and lines
Test execution: < 10 seconds
Failure rate: 0%
```

### Example Test (Reference Pattern)

```python
# tests/test_queue.py
import pytest
from task_processor.queue import AsyncTaskQueue

@pytest.mark.asyncio
async def test_queue_respects_max_concurrent():
    """
    Given: AsyncTaskQueue with max_concurrent=2
    When: 5 tasks are queued
    Then: Never more than 2 run simultaneously
    """
    queue = AsyncTaskQueue(max_concurrent=2)
    concurrent_count = 0
    max_seen = 0
    
    async def tracked_task(delay):
        nonlocal concurrent_count, max_seen
        concurrent_count += 1
        max_seen = max(max_seen, concurrent_count)
        await asyncio.sleep(delay)
        concurrent_count -= 1
    
    # Add 5 tasks
    for i in range(5):
        await queue.add(tracked_task, 0.1)
    
    # Process all
    results = await queue.process_all()
    
    # Verify constraint
    assert max_seen <= 2, f"Max concurrent violated: {max_seen} > 2"
    assert len(results) == 5, "All 5 tasks should complete"
```

---

## 📋 Feature Specifications

### Feature 1: AsyncTaskQueue

**File:** `src/task_processor/queue.py`

**Class Definition:**
```python
class AsyncTaskQueue:
    def __init__(self, max_concurrent: int = 5) -> None:
        """Initialize queue with concurrency limit."""
        
    async def add(self, coro: Coroutine, *args, **kwargs) -> Task:
        """Add task to queue, returns Task ID."""
        
    async def process_all(self) -> List[TaskResult]:
        """Process all queued tasks. Waits for completion."""
        
    async def process_one(self) -> Optional[TaskResult]:
        """Process single task from queue."""
        
    def get_stats(self) -> Dict[str, int]:
        """Return statistics: total, completed, failed, pending."""
```

**Tests Required (15+ tests):**
- Empty queue behavior
- Single task processing
- Multiple tasks in order
- Concurrency limit enforcement
- Exception handling
- Task cancellation
- Statistics accuracy
- Queue state after completion

### Feature 2: RetryMechanism

**File:** `src/task_processor/retry.py`

**Class Definition:**
```python
class RetryMechanism:
    def __init__(
        self,
        max_retries: int = 3,
        base_delay: float = 1.0,
        multiplier: float = 2.0,
        jitter: bool = True
    ) -> None:
        """Configure retry behavior."""
        
    async def execute_with_retry(
        self,
        coro: Coroutine,
        *args,
        **kwargs
    ) -> Any:
        """Execute with automatic retry."""
        
    def calculate_backoff(self, attempt: int) -> float:
        """Calculate delay for attempt number."""
```

**Tests Required (12+ tests):**
- Exponential backoff calculation
- Jitter reduces variance
- Max retries respected
- Successful retry recovery
- Exception propagation after max retries
- Dead-letter queue population
- Different exception types handling

### Feature 3: Monitoring

**File:** `src/task_processor/monitoring.py`

**Class Definition:**
```python
class Monitoring:
    def __init__(self) -> None:
        """Initialize metrics."""
        
    async def record_task_completion(self, duration: float, success: bool) -> None:
        """Record task completion metrics."""
        
    def get_metrics(self) -> Dict[str, Any]:
        """Get current metrics snapshot."""
        
    def export_prometheus(self) -> str:
        """Export metrics in Prometheus format."""
        
    def reset(self) -> None:
        """Reset all metrics."""
```

**Tests Required (10+ tests):**
- Metrics initialization
- Recording completions
- Calculating averages
- Prometheus format correctness
- Metrics reset
- Concurrent updates thread-safety

---

## 🚀 Implementation Phases

### Phase 1: Setup & Infrastructure
**Iterations 1-5:**
- [ ] Create directory structure
- [ ] Write setup.py with dependencies
- [ ] Create pytest.ini configuration
- [ ] Write conftest.py with fixtures
- [ ] Create __init__.py files
- [ ] Write type definitions (types.py)
- [ ] Write exception classes (exceptions.py)

**Exit Criteria:** 
- Project structure complete
- Test runner works: `pytest tests/`

### Phase 2: AsyncTaskQueue
**Iterations 6-20:**
- [ ] Test: `test_queue_add_single_task`
- [ ] Implement: Queue.add() method
- [ ] Test: `test_queue_process_order`
- [ ] Implement: Queue.process_all() method
- [ ] Test: `test_queue_concurrency_limit`
- [ ] Improve: Concurrency enforcement
- [ ] Test: `test_queue_exception_handling`
- [ ] Test: `test_queue_statistics`
- [ ] Refactor: Performance optimization
- [ ] Achieve: 90%+ coverage

**Exit Criteria:**
- 15+ tests passing
- All queue features working
- 90%+ coverage for queue.py
- No linting errors

### Phase 3: RetryMechanism
**Iterations 21-32:**
- [ ] Test: `test_retry_exponential_backoff`
- [ ] Implement: Backoff calculation
- [ ] Test: `test_retry_jitter`
- [ ] Implement: Jitter logic
- [ ] Test: `test_retry_max_attempts`
- [ ] Implement: Max retries check
- [ ] Test: `test_dead_letter_queue`
- [ ] Refactor: Code optimization
- [ ] Achieve: 90%+ coverage

**Exit Criteria:**
- 12+ tests passing
- Retry logic working
- 90%+ coverage for retry.py

### Phase 4: Monitoring
**Iterations 33-40:**
- [ ] Test: `test_metrics_recording`
- [ ] Implement: Metrics class
- [ ] Test: `test_prometheus_export`
- [ ] Implement: Export function
- [ ] Test: `test_metrics_accuracy`
- [ ] Achieve: 90%+ coverage

**Exit Criteria:**
- 10+ tests passing
- Metrics tracking works
- 90%+ coverage for monitoring.py

### Phase 5: Integration & Documentation
**Iterations 41-50:**
- [ ] Integration tests
- [ ] Documentation generation
- [ ] Example scripts
- [ ] Final test run
- [ ] Coverage report
- [ ] Set completion token

**Exit Criteria:**
- 100+ total tests passing
- 90%+ overall coverage
- All documentation complete
- Zero linting errors
- `<promise>COMPLETE</promise>` in PROGRESS.md

---

## 🔍 Quality Standards

### Code Quality Checks
```bash
# Format code (must run before each commit)
black src/ tests/

# Linting (must pass with 0 errors)
pylint src/ --fail-under=9.0

# Type checking (must have no errors)
mypy src/ --strict

# Testing (must pass all tests)
pytest tests/ -v

# Coverage (must be >= 90%)
pytest tests/ --cov=src --cov-report=term --cov-fail-under=90
```

### Commit Requirements
Before each commit:
1. All tests pass: `pytest`
2. No linting errors: `black` and `pylint`
3. Type check passes: `mypy`
4. Coverage >= 90%
5. Meaningful commit message following conventional commits

### Continuous Integration
The agent should maintain:
- **Test Coverage:** >= 90% (branches and lines)
- **Code Quality:** Zero pylint errors
- **Type Safety:** Zero mypy warnings
- **Performance:** Test suite completes in < 10 seconds

---

## 📚 Code Examples (Reference)

These examples show the expected API after implementation:

```python
# Example 1: Basic Usage
from task_processor.queue import AsyncTaskQueue

async def main():
    queue = AsyncTaskQueue(max_concurrent=3)
    
    async def process_item(item_id):
        print(f"Processing {item_id}")
        await asyncio.sleep(1)
        return item_id
    
    # Add 10 tasks
    for i in range(10):
        await queue.add(process_item, i)
    
    # Process all
    results = await queue.process_all()
    print(f"Processed {len(results)} items")

# Example 2: With Retry Logic
from task_processor.retry import RetryMechanism

async def unreliable_operation():
    raise ConnectionError("Network down")

mechanism = RetryMechanism(max_retries=3, base_delay=1.0)
try:
    result = await mechanism.execute_with_retry(unreliable_operation)
except Exception as e:
    print(f"Failed after retries: {e}")

# Example 3: Monitoring
from task_processor.monitoring import Monitoring

monitor = Monitoring()
metrics = monitor.get_metrics()
print(f"Total processed: {metrics['total_processed']}")
print(f"Success rate: {metrics['success_rate']}")
```

---

## 🛠️ Development Commands

```bash
# Setup environment
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Run tests
pytest tests/ -v

# Run tests with coverage
pytest tests/ --cov=src --cov-report=html

# Format code
black src/ tests/

# Lint code
pylint src/

# Type checking
mypy src/ --strict

# Run single test
pytest tests/test_queue.py::test_queue_add_single_task -v

# Debug mode
pytest tests/ -v -s --tb=long
```

---

## 📌 Important Notes for the Agent

### Critical Rules
1. **TDD is mandatory:** Test BEFORE implementation
2. **One test at a time:** Implement, then move to next
3. **Run tests frequently:** After each small change
4. **Keep commits small:** One feature per commit
5. **Document as you go:** Docstrings for every function

### When Tests Fail
1. Read error message carefully
2. Review the test to understand expected behavior
3. Check recent changes
4. Fix implementation to match test expectation
5. Re-run test
6. Run full suite to check for regressions

### Performance Notes
- Use `pytest -n auto` for parallel test runs (install pytest-xdist)
- Keep test fixtures minimal
- Use mocks for external dependencies
- Clean up resources in test teardown

---

## 🏁 Completion Checklist

Before declaring completion, verify ALL are true:

- [ ] 100+ tests written and passing
- [ ] Code coverage report shows 90%+
- [ ] `black`, `pylint`, `mypy` all pass with zero errors
- [ ] Documentation complete in docs/ folder
- [ ] Example scripts in docs/examples.md
- [ ] Git history shows incremental development
- [ ] Final full test run: `pytest tests/ --cov` shows 90%+
- [ ] Progress file has <promise>COMPLETE</promise> token
- [ ] Agent logs final completion message

**Completion Message Format:**
```
Project async-task-processor has been successfully completed!
- Total tests: [NUMBER]
- Code coverage: [PERCENTAGE]%
- Build time: [DURATION]
- Status: READY FOR PRODUCTION
```

---

## 📞 Agent Directives

### Every Iteration:
1. Read current PROGRESS.md
2. Continue from last completed task
3. Write one test for next feature
4. Implement minimal code to pass test
5. Run full test suite
6. Update PROGRESS.md with results
7. Commit changes with meaningful message

### Every 5 Iterations:
1. Generate coverage report
2. Run all quality checks
3. Update project documentation
4. Verify no regressions
5. Create iteration summary in PROGRESS.md

### Special Actions:
- If test fails: Debug, fix implementation, retry
- If coverage drops: Write more tests for uncovered code
- If linting fails: Run `black` and `pylint --fix`
- If performance degrades: Profile and optimize hot paths

---

Created: 2026-05-15
For: AI Jail Autonomous Development Agent v2.0
Purpose: Demonstrate autonomous Python development with TDD
