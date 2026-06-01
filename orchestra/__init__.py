from pathlib import Path

from .services import OrchestraService
from .storage import JsonStore


def create_app():
    from flask import Flask
    from .routes import bp

    app = Flask(
        __name__,
        template_folder=str(Path(__file__).resolve().parent.parent / "templates"),
        static_folder=str(Path(__file__).resolve().parent.parent / "static"),
    )
    app.config["SECRET_KEY"] = "local-orchestra-dev"

    store = JsonStore(Path(__file__).resolve().parent.parent / "data" / "orchestra_state.json")
    service = OrchestraService(store)
    app.extensions["orchestra_service"] = service
    app.register_blueprint(bp)

    async def async_startup() -> None:
        await service.ensure_seed_data()

    app.async_startup = async_startup  # type: ignore[attr-defined]
    return app
