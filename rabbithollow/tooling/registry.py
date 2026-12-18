import json
from pathlib import Path
from .contracts import ToolDefinition

class ToolRegistryError(ValueError):
    pass

class ToolRegistry:
    def __init__(self, path: Path):
        self.path = path
        raw = json.loads(path.read_text(encoding="utf-8"))
        definitions = [ToolDefinition.model_validate(item) for item in raw.get("tools", [])]
        self._tools = {item.id: item for item in definitions}
        if len(self._tools) != len(definitions):
            raise ToolRegistryError("Katalog obsahuje duplicitní ID nástroje.")

    def list(self) -> list[ToolDefinition]:
        return list(self._tools.values())

    def get(self, tool_id: str) -> ToolDefinition:
        try:
            return self._tools[tool_id]
        except KeyError as exc:
            raise ToolRegistryError(f"Nástroj '{tool_id}' není registrován.") from exc
