import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from orchestra.services import OrchestraService
from orchestra.storage import JsonStore


def test_project_flow_completes(tmp_path):
    asyncio.get_event_loop().run_until_complete(_project_flow_completes(tmp_path))


async def _project_flow_completes(tmp_path):
    service = OrchestraService(JsonStore(tmp_path / "state.json"))
    await service.ensure_seed_data()

    run = await service.submit_project("Demo", "# Demo\n- Build API\n- Add tests")
    await service.run_once(run.id)
    state = await service.snapshot()

    saved = state["runs"][0]
    assert saved["status"] == "complete"
    assert len(saved["tasks"]) == 2
    assert all(task["status"] == "complete" for task in saved["tasks"])
    assert state["metrics"]["escape_attempts"] == 0


if __name__ == "__main__":
    test_project_flow_completes(Path(".test-state"))
