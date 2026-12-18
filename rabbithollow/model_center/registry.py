import json
from pathlib import Path
from .schemas import ModelManifest

class RegistryError(ValueError):
    pass

class ModelRegistry:
    """Načítá pouze lokální, kontrolovaný katalog modelů."""
    def __init__(self, path: Path):
        self.path = path
        self._models: dict[str, ModelManifest] = {}
        self.reload()

    def reload(self) -> None:
        raw = json.loads(self.path.read_text(encoding="utf-8"))
        models = [ModelManifest.model_validate(x) for x in raw.get("models", [])]
        indexed = {x.id: x for x in models}
        if len(indexed) != len(models):
            raise RegistryError("Katalog obsahuje duplicitní ID modelu.")
        self._models = indexed

    def list(self) -> list[ModelManifest]:
        return list(self._models.values())

    def get(self, model_id: str) -> ModelManifest:
        try:
            return self._models[model_id]
        except KeyError as exc:
            raise RegistryError(f"Model '{model_id}' není v lokálním katalogu.") from exc
