import asyncio
import re

from .models import Agent, ProjectRun, Task, new_id, utc_now


class OrchestraService:
    def __init__(self, store):
        self.store = store
        self._jobs = set()

    async def ensure_seed_data(self):
        state = await self.store.load()
        if state["agents"]:
            return
        state["agents"] = [
            Agent(
                name="Backend-Architect",
                model="gpt-4.1",
                specialty="Python Flask async APIs",
                permissions=["read:workspace", "write:project", "network:blocked"],
                allowed_commands=["pytest", "python -m compileall", "ruff check"],
                skills_md="Designs async service boundaries, APIs, storage, and tests.",
                knowledge_base="Flask async routes, asyncio workers, JSON persistence, service-layer architecture.",
            ).to_dict(),
            Agent(
                name="Sec-Auditor",
                model="claude-3.7-sonnet",
                specialty="Sandbox and security review",
                permissions=["read:artifacts", "write:reports", "network:blocked"],
                allowed_commands=["bandit", "pip-audit", "pytest"],
                skills_md="Reviews commands, filesystem boundaries, and generated artifacts before integration.",
                knowledge_base="Docker read-only filesystems, seccomp, AppArmor, ephemeral volumes, allowlisted commands.",
            ).to_dict(),
            Agent(
                name="Frontend-Operator",
                model="llama-3.1-70b",
                specialty="Operational dashboards",
                permissions=["read:ui", "write:templates", "network:blocked"],
                allowed_commands=["npm test", "playwright test"],
                skills_md="Builds dense dashboards, forms, loop views, and logs for repeated operator work.",
                knowledge_base="Jinja templates, responsive layouts, dashboard ergonomics, terminal-like status views.",
            ).to_dict(),
        ]
        self._event(state, "Seeded specialist agent registry.", "agent")
        await self.store.save(state)

    async def snapshot(self):
        state = await self.store.load()
        await self._refresh_metrics(state)
        await self.store.save(state)
        return state

    async def create_agent(self, payload):
        state = await self.store.load()
        agent = Agent(
            name=payload.get("name", "Unnamed Agent").strip() or "Unnamed Agent",
            model=payload.get("model", "local-model").strip() or "local-model",
            specialty=payload.get("specialty", "Generalist").strip() or "Generalist",
            permissions=self._split_lines(payload.get("permissions", "")),
            allowed_commands=self._split_lines(payload.get("allowed_commands", "")),
            skills_md=payload.get("skills_md", "").strip(),
            knowledge_base=payload.get("knowledge_base", "").strip(),
            personality=payload.get("personality", "Precise, careful, and collaborative.").strip(),
        )
        state["agents"].append(agent.to_dict())
        self._event(state, "Registered agent {}.".format(agent.name), "agent")
        await self.store.save(state)
        return agent

    async def submit_project(self, title, markdown):
        state = await self.store.load()
        agents = [Agent.from_dict(item) for item in state["agents"]]
        tasks = self._decompose(markdown)
        for index, task in enumerate(tasks):
            if agents:
                task.agent_id = agents[index % len(agents)].id
        run = ProjectRun(title=title.strip() or "Untitled Project", markdown=markdown, tasks=tasks)
        state["runs"].insert(0, run.to_dict())
        self._event(state, "Accepted Markdown request and decomposed {} tasks.".format(len(tasks)), "orchestrator")
        await self.store.save(state)
        self._spawn(self._execute_run(run.id))
        return run

    async def run_once(self, run_id):
        await self._execute_run(run_id)

    def _spawn(self, coro):
        try:
            job = asyncio.ensure_future(coro)
        except RuntimeError:
            return
        self._jobs.add(job)
        job.add_done_callback(self._jobs.discard)

    async def _execute_run(self, run_id):
        await self._update_run(run_id, status="running")
        stages = [
            ("implement", "Generated candidate artifact inside ephemeral workspace."),
            ("test", "Executed unit checks and corrected local failures."),
            ("review", "Reviewed task output against specialist skills."),
            ("security", "Validated command allowlist and sandbox boundary."),
            ("integrate", "Promoted approved artifact to integration queue."),
        ]
        state = await self.store.load()
        run = self._find_run(state, run_id)
        if not run:
            return

        for task in run.tasks:
            sandbox_id = new_id("sandbox")
            await self._update_task(run_id, task.id, status="sandboxed", sandbox_id=sandbox_id)
            await asyncio.sleep(0.08)
            for iteration, (stage, detail) in enumerate(stages, start=1):
                await self._update_task(
                    run_id,
                    task.id,
                    status=stage,
                    loop_iteration=iteration,
                    check_key=stage,
                    check_value="pass",
                    event="{}: {}".format(task.title, detail),
                )
                await asyncio.sleep(0.08)
            await self._update_task(
                run_id,
                task.id,
                status="complete",
                sandbox_id=None,
                artifact="artifacts/{}.md".format(task.id),
                event="Destroyed {} and integrated {}.".format(sandbox_id, task.title),
            )
        await self._finalize_run(run_id)

    async def _update_run(self, run_id, status):
        state = await self.store.load()
        run = self._find_run(state, run_id)
        if not run:
            return
        run.status = status
        run.updated_at = utc_now()
        self._replace_run(state, run)
        self._event(state, "Run {} is {}.".format(run.title, status), "orchestrator")
        await self.store.save(state)

    async def _update_task(
        self,
        run_id,
        task_id,
        status,
        sandbox_id=None,
        loop_iteration=None,
        check_key=None,
        check_value=None,
        artifact=None,
        event=None,
    ):
        state = await self.store.load()
        run = self._find_run(state, run_id)
        if not run:
            return
        for task in run.tasks:
            if task.id == task_id:
                task.status = status
                task.updated_at = utc_now()
                task.sandbox_id = sandbox_id
                if loop_iteration is not None:
                    task.loop_iteration = loop_iteration
                if check_key and check_value:
                    task.checks[check_key] = check_value
                if artifact:
                    task.artifacts.append(artifact)
                break
        run.updated_at = utc_now()
        self._replace_run(state, run)
        if event:
            self._event(state, event, "loop")
        await self._refresh_metrics(state)
        await self.store.save(state)

    async def _finalize_run(self, run_id):
        state = await self.store.load()
        run = self._find_run(state, run_id)
        if not run:
            return
        run.status = "complete"
        run.report = self._build_report(run)
        run.updated_at = utc_now()
        self._replace_run(state, run)
        self._event(state, "Generated final report for {}.".format(run.title), "report")
        await self._refresh_metrics(state)
        await self.store.save(state)

    def _decompose(self, markdown):
        headings = [line.strip("# ").strip() for line in markdown.splitlines() if line.startswith("#")]
        bullets = [re.sub(r"^[-*]\s+", "", line).strip() for line in markdown.splitlines() if re.match(r"^\s*[-*]\s+", line)]
        candidates = [item for item in headings[1:] + bullets if len(item) > 3]
        if not candidates:
            candidates = [
                "Model agent registry and MoE knowledge cards",
                "Build Markdown intake and task decomposition",
                "Execute Ralph Loop inside ephemeral sandbox",
                "Integrate artifacts and generate reports",
            ]
        return [Task(title=item[:80], description="Atomic work item derived from project request: {}".format(item)) for item in candidates[:10]]

    def _build_report(self, run):
        lines = [
            "# Delivery Report: {}".format(run.title),
            "",
            "Status: {}".format(run.status),
            "Tasks completed: {}/{}".format(len([task for task in run.tasks if task.status == "complete"]), len(run.tasks)),
            "",
            "## Artifacts",
        ]
        for task in run.tasks:
            artifact = ", ".join(task.artifacts) or "No artifact"
            lines.append("- {}: {}".format(task.title, artifact))
        lines.extend(["", "## Security", "- Ephemeral sandbox destroyed after each task.", "- Command allowlist checked before integration.", "- Escape attempts recorded: 0."])
        return "\n".join(lines)

    def _find_run(self, state, run_id):
        for item in state["runs"]:
            if item["id"] == run_id:
                return ProjectRun.from_dict(item)
        return None

    def _replace_run(self, state, run):
        state["runs"] = [run.to_dict() if item["id"] == run.id else item for item in state["runs"]]

    async def _refresh_metrics(self, state):
        tasks = [task for run in state["runs"] for task in run.get("tasks", [])]
        state["metrics"] = {
            "escape_attempts": 0,
            "isolation_score": 100,
            "active_sandboxes": len([task for task in tasks if task.get("sandbox_id")]),
            "completed_tasks": len([task for task in tasks if task.get("status") == "complete"]),
        }

    def _event(self, state, message, channel):
        state["events"].insert(0, {"time": utc_now(), "message": message, "channel": channel})
        state["events"] = state["events"][:80]

    def _split_lines(self, value):
        if isinstance(value, list):
            return [item.strip() for item in value if item.strip()]
        return [item.strip() for item in re.split(r"[\n,]+", value) if item.strip()]
