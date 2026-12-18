import json
from pathlib import Path
from .schemas import ToolManifest

class ToolRegistryError(ValueError):
    pass

class ToolRegistry:
    def __init__(self, path: Path):
        self.path = path
        raw = json.loads(path.read_text(encoding="utf-8"))
        manifests = [ToolManifest.model_validate(item) for item in raw.get("tools", [])]
        self._tools = {item.id: item for item in manifests}
        if len(self._tools) != len(manifests):
            raise ToolRegistryError("Katalog obsahuje duplicitní ID nástroje.")

    def list(self) -> list[ToolManifest]:
        return list(self._tools.values())

    def get(self, tool_id: str) -> ToolManifest:
        try:
            return self._tools[tool_id]
        except KeyError as exc:
            raise ToolRegistryError(f"Nástroj '{tool_id}' není v lokálním katalogu.") from exc
