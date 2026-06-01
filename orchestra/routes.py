from flask import Blueprint, current_app, jsonify, redirect, render_template, request, url_for

from .services import OrchestraService

bp = Blueprint("main", __name__)


def service():
    return current_app.extensions["orchestra_service"]


@bp.get("/")
async def dashboard():
    state = await service().snapshot()
    return render_template("dashboard.html", state=state, page="dashboard")


@bp.get("/agents")
async def agents():
    state = await service().snapshot()
    return render_template("agents.html", state=state, page="agents")


@bp.post("/agents")
async def create_agent():
    await service().create_agent(dict(request.form))
    return redirect(url_for("main.agents"))


@bp.get("/loop")
async def loop():
    state = await service().snapshot()
    return render_template("loop.html", state=state, page="loop")


@bp.get("/reports")
async def reports():
    state = await service().snapshot()
    return render_template("reports.html", state=state, page="reports")


@bp.post("/projects")
async def submit_project():
    await service().submit_project(request.form.get("title", ""), request.form.get("markdown", ""))
    return redirect(url_for("main.loop"))


@bp.get("/api/state")
async def api_state():
    return jsonify(await service().snapshot())


@bp.post("/api/agents")
async def api_create_agent():
    payload = request.get_json(silent=True) or {}
    agent = await service().create_agent(payload)
    return jsonify(agent.to_dict()), 201


@bp.post("/api/projects")
async def api_submit_project():
    payload = request.get_json(silent=True) or {}
    run = await service().submit_project(payload.get("title", ""), payload.get("markdown", ""))
    return jsonify(run.to_dict()), 202
