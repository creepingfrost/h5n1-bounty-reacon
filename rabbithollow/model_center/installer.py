import hashlib
import shutil
import tempfile
from pathlib import Path
from typing import Protocol
from .registry import ModelRegistry
from .schemas import InstallResult, ModelStatus

class SnapshotDownloader(Protocol):
    def download(self, repository: str, revision: str, destination: Path) -> Path: ...

class HuggingFaceSnapshotDownloader:
    def download(self, repository: str, revision: str, destination: Path) -> Path:
        try:
            from huggingface_hub import snapshot_download
        except ImportError as exc:
            raise RuntimeError("Chybí volitelná závislost huggingface_hub.") from exc
        return Path(snapshot_download(repo_id=repository, revision=revision, local_dir=str(destination)))

class ModelInstaller:
    """Bezpečné stažení do staging adresáře; nikdy nespouští kód staženého modelu."""
    def __init__(self, registry: ModelRegistry, models_dir: Path, downloader: SnapshotDownloader | None = None):
        self.registry = registry
        self.models_dir = models_dir.resolve()
        self.downloader = downloader or HuggingFaceSnapshotDownloader()

    def install(self, model_id: str, accept_license: bool = False) -> InstallResult:
        manifest = self.registry.get(model_id)
        if not accept_license:
            return InstallResult(model_id=model_id, status=ModelStatus.FAILED, message="Instalace vyžaduje výslovné potvrzení licence.")
        if manifest.provider != "huggingface":
            return InstallResult(model_id=model_id, status=ModelStatus.FAILED, message="Nepodporovaný provider.")
        self.models_dir.mkdir(parents=True, exist_ok=True)
        target = (self.models_dir / manifest.id).resolve()
        if self.models_dir not in target.parents:
            raise ValueError("Neplatná cesta modelu.")
        staging = Path(tempfile.mkdtemp(prefix=f".{manifest.id}-", dir=self.models_dir))
        try:
            downloaded = self.downloader.download(manifest.repository, manifest.revision, staging)
            self._verify_artifacts(manifest, downloaded)
            (downloaded / ".rabbithollow-model.json").write_text(manifest.model_dump_json(indent=2), encoding="utf-8")
            backup = self.models_dir / f".{manifest.id}.previous"
            if target.exists():
                if backup.exists():
                    shutil.rmtree(backup)
                target.rename(backup)
            try:
                downloaded.rename(target)
            except Exception:
                if backup.exists() and not target.exists():
                    backup.rename(target)
                raise
            shutil.rmtree(backup, ignore_errors=True)
            return InstallResult(model_id=model_id, status=ModelStatus.DOWNLOADED, path=str(target), message="Model stažen a integrita ověřena. Runtime a inference zatím nejsou otestované.")
        except Exception as exc:
            return InstallResult(model_id=model_id, status=ModelStatus.FAILED, message=f"Instalace selhala: {type(exc).__name__}: {exc}")
        finally:
            shutil.rmtree(staging, ignore_errors=True)

    @staticmethod
    def _verify_artifacts(manifest, root: Path) -> None:
        for artifact in manifest.artifacts:
            rel = Path(artifact.filename)
            if rel.is_absolute() or ".." in rel.parts:
                raise ValueError("Nebezpečná cesta artefaktu v manifestu.")
            path = (root / rel).resolve()
            if root.resolve() not in path.parents or not path.is_file():
                raise FileNotFoundError(f"Chybí artefakt: {artifact.filename}")
            if artifact.sha256:
                digest = hashlib.sha256()
                with path.open("rb") as stream:
                    for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                        digest.update(chunk)
                if digest.hexdigest().lower() != artifact.sha256.lower():
                    raise ValueError(f"Nesouhlasí SHA-256: {artifact.filename}")
