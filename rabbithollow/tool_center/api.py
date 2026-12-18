import os
from pathlib import Path
from fastapi import APIRouter, HTTPException
from .installer import ToolInstaller
from .registry import ToolRegistry, ToolRegistryError
from .schemas import ToolInstallRequest

def create_router(registry_path: Path | None = None, tools_dir: Path | None = None, installer: ToolInstaller | None = None) -> APIRouter:
    root = Path(__file__).resolve().parents[2]
    registry_path = registry_path or Path(os.getenv("RH_TOOL_INSTALL_REGISTRY", root / "config" / "tool-installs.json"))
    tools_dir = tools_dir or Path(os.getenv("RH_TOOLS_DIR", Path.home() / ".rabbithollow" / "tools"))
    registry = ToolRegistry(registry_path)
    manager = installer or ToolInstaller(registry, tools_dir)
    router = APIRouter(prefix="/api/tools", tags=["tool-center"])

    @router.get("")
    def list_tools():
        result = []
        for item in registry.list():
            installed_path = tools_dir / item.id / item.version
            result.append({
                "id": item.id, "name": item.name, "version": item.version,
                "category": item.category, "license": item.license,
                "description": item.description, "use_profile": item.use_profile,
                "enabled": False, "installed": installed_path.is_dir(),
                "status": "installed" if installed_path.is_dir() else "available",
            })
        return result

    @router.post("/install")
    def install_tool(request: ToolInstallRequest):
        try:
            result = manager.install(request.tool_id, request.accept_license)
        except ToolRegistryError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        return result.model_dump(mode="json")

    return router
