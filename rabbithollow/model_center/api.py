import os
from pathlib import Path
from fastapi import FastAPI, HTTPException
from .doctor import ModelDoctor
from .installer import ModelInstaller
from .registry import ModelRegistry, RegistryError
from .schemas import InstallRequest
from rabbithollow.tool_center.api import create_router as create_tool_router
from rabbithollow.bounty_intelligence.api import create_router as create_bounty_router
from rabbithollow.agent_runtime.api import create_router as create_agent_router
from rabbithollow.agent_runtime.runtime import AgentRuntime
from rabbithollow.crypto_lab.api import create_router as create_crypto_lab_router

def create_app(registry_path: Path | None = None, models_dir: Path | None = None, installer: ModelInstaller | None = None, agent_runtime: AgentRuntime | None = None) -> FastAPI:
    root = Path(__file__).resolve().parents[2]
    registry_path = registry_path or Path(os.getenv("RH_MODEL_REGISTRY", root / "config" / "models.json"))
    models_dir = models_dir or Path(os.getenv("RH_MODELS_DIR", Path.home() / ".rabbithollow" / "models"))
    registry = ModelRegistry(registry_path)
    manager = installer or ModelInstaller(registry, models_dir)
    doctor = ModelDoctor(models_dir)
    app = FastAPI(title="RabbitHollow Control Plane", version="0.2.0")
    app.include_router(create_tool_router())
    app.include_router(create_bounty_router())
    app.include_router(create_crypto_lab_router())
    # Agent API is opt-in: the host must inject a runtime with explicitly provisioned grants.
    if agent_runtime is not None:
        app.include_router(create_agent_router(agent_runtime))

    @app.get("/health")
    def health():
        return {"status": "ok", "component": "model-center"}

    @app.get("/api/models")
    def list_models():
        return [item.model_dump(mode="json") for item in registry.list()]

    @app.get("/api/models/hardware")
    def hardware():
        return doctor.hardware().model_dump(mode="json")

    @app.post("/api/models/install")
    def install_model(request: InstallRequest):
        try:
            result = manager.install(request.model_id, request.accept_license)
        except RegistryError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        return result.model_dump(mode="json")

    @app.get("/api/models/{model_id}/diagnostics")
    def diagnostics(model_id: str):
        try:
            manifest = registry.get(model_id)
        except RegistryError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        return [item.model_dump(mode="json") for item in doctor.inspect_model(models_dir / manifest.id)]

    return app

app = create_app()
