import json
from pathlib import Path

from .schemas import CryptoToolCatalog, CryptoToolManifest


class CryptoCatalogError(ValueError):
    pass


class CryptoToolRegistry:
    def __init__(self, path: Path):
        self.path = path
        try:
            raw = json.loads(path.read_text(encoding="utf-8"))
            catalog = CryptoToolCatalog.model_validate(raw)
        except (OSError, json.JSONDecodeError, ValueError) as exc:
            raise CryptoCatalogError(f"Crypto katalog nelze načíst: {exc}") from exc

        self._tools = {tool.id: tool for tool in catalog.tools}
        if len(self._tools) != len(catalog.tools):
            raise CryptoCatalogError("Crypto katalog obsahuje duplicitní ID nástroje.")

    def list(self) -> list[CryptoToolManifest]:
        return list(self._tools.values())

    def get(self, tool_id: str) -> CryptoToolManifest:
        try:
            return self._tools[tool_id]
        except KeyError as exc:
            raise CryptoCatalogError(f"Crypto nástroj '{tool_id}' není v katalogu.") from exc
