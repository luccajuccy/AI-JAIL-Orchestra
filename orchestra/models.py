from datetime import datetime
from uuid import uuid4


def utc_now():
    return datetime.utcnow().replace(microsecond=0).isoformat() + "Z"


def new_id(prefix):
    return "{}_{}".format(prefix, uuid4().hex[:10])


class Agent(object):
    def __init__(
        self,
        name,
        model,
        specialty,
        permissions,
        allowed_commands,
        skills_md,
        knowledge_base,
        personality="Precise, careful, and collaborative.",
        id=None,
        status="ready",
        created_at=None,
    ):
        self.id = id or new_id("agent")
        self.name = name
        self.model = model
        self.specialty = specialty
        self.permissions = permissions
        self.allowed_commands = allowed_commands
        self.skills_md = skills_md
        self.knowledge_base = knowledge_base
        self.personality = personality
        self.status = status
        self.created_at = created_at or utc_now()

    @classmethod
    def from_dict(cls, payload):
        return cls(**payload)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "model": self.model,
            "specialty": self.specialty,
            "permissions": self.permissions,
            "allowed_commands": self.allowed_commands,
            "skills_md": self.skills_md,
            "knowledge_base": self.knowledge_base,
            "personality": self.personality,
            "status": self.status,
            "created_at": self.created_at,
        }


class Task(object):
    def __init__(
        self,
        title,
        description,
        agent_id=None,
        status="queued",
        loop_iteration=0,
        sandbox_id=None,
        checks=None,
        artifacts=None,
        id=None,
        created_at=None,
        updated_at=None,
    ):
        self.id = id or new_id("task")
        self.title = title
        self.description = description
        self.agent_id = agent_id
        self.status = status
        self.loop_iteration = loop_iteration
        self.sandbox_id = sandbox_id
        self.checks = checks or {}
        self.artifacts = artifacts or []
        self.created_at = created_at or utc_now()
        self.updated_at = updated_at or utc_now()

    @classmethod
    def from_dict(cls, payload):
        return cls(**payload)

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "agent_id": self.agent_id,
            "status": self.status,
            "loop_iteration": self.loop_iteration,
            "sandbox_id": self.sandbox_id,
            "checks": self.checks,
            "artifacts": self.artifacts,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }


class ProjectRun(object):
    def __init__(
        self,
        title,
        markdown,
        tasks,
        status="queued",
        report="",
        id=None,
        created_at=None,
        updated_at=None,
    ):
        self.id = id or new_id("run")
        self.title = title
        self.markdown = markdown
        self.tasks = tasks
        self.status = status
        self.report = report
        self.created_at = created_at or utc_now()
        self.updated_at = updated_at or utc_now()

    @classmethod
    def from_dict(cls, payload):
        tasks = [Task.from_dict(item) for item in payload.get("tasks", [])]
        return cls(
            id=payload["id"],
            title=payload["title"],
            markdown=payload["markdown"],
            tasks=tasks,
            status=payload.get("status", "queued"),
            report=payload.get("report", ""),
            created_at=payload.get("created_at", utc_now()),
            updated_at=payload.get("updated_at", utc_now()),
        )

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "markdown": self.markdown,
            "tasks": [task.to_dict() for task in self.tasks],
            "status": self.status,
            "report": self.report,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

