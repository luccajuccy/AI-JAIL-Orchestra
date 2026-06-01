import asyncio
import json
from copy import deepcopy
from pathlib import Path


DEFAULT_STATE = {
    "agents": [],
    "runs": [],
    "events": [],
    "metrics": {
        "escape_attempts": 0,
        "isolation_score": 100,
        "active_sandboxes": 0,
        "completed_tasks": 0,
    },
}


class JsonStore:
    def __init__(self, path):
        self.path = path
        self._lock = asyncio.Lock()

    async def load(self):
        async with self._lock:
            loop = asyncio.get_event_loop()
            return await loop.run_in_executor(None, self._load_sync)

    async def save(self, state):
        async with self._lock:
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, self._save_sync, deepcopy(state))

    def _load_sync(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self._save_sync(deepcopy(DEFAULT_STATE))
        with self.path.open("r", encoding="utf-8") as handle:
            state = json.load(handle)
        return {**deepcopy(DEFAULT_STATE), **state}

    def _save_sync(self, state):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temp_path = self.path.with_suffix(".tmp")
        with temp_path.open("w", encoding="utf-8") as handle:
            json.dump(state, handle, indent=2, ensure_ascii=False)
        temp_path.replace(self.path)
