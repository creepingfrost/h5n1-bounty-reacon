import hashlib
import json
import os
import platform
import shutil
import stat
import tarfile
import tempfile
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path, PurePosixPath
from .registry import ToolRegistry
from .schemas import ToolInstallResult, ToolInstallStatus

API_ROOT = "https://api.github.com/repos/"
MAX_METADATA_BYTES = 5_000_000
CHUNK_SIZE = 1024 * 1024

class GitHubReleaseClient:
    """Načítá pouze konkrétní release a jeho assety z GitHub API."""
    def release(self, repository: str, tag: str) -> dict:
        url = f"{API_ROOT}{repository}/releases/tags/{urllib.parse.quote(tag, safe='')}"
        request = urllib.request.Request(url, headers={"Accept":"application/vnd.github+json","User-Agent":"RabbitHollow-ToolCenter/0.1"})
        with urllib.request.urlopen(request, timeout=20) as response:
            if response.status != 200 or len(response.read(MAX_METADATA_BYTES + 1)) > MAX_METADATA_BYTES:
                raise RuntimeError("GitHub release metadata je nedostupná nebo příliš velká.")
            response = urllib.request.urlopen(request, timeout=20)
            try:
                payload = response.read(MAX_METADATA_BYTES + 1)
            finally:
                response.close()
        if len(payload) > MAX_METADATA_BYTES:
            raise RuntimeError("GitHub release metadata překračuje limit.")
        data = json.loads(payload)
        if data.get("tag_name") != tag or data.get("draft") or data.get("prerelease"):
            raise RuntimeError("Release neodpovídá připnuté stabilní verzi.")
        return data

    def download(self, url: str, destination: Path, limit: int) -> None:
        parsed = urllib.parse.urlsplit(url)
        if parsed.scheme != "https" or parsed.hostname != "github.com":
            raise ValueError("Asset musí pocházet z HTTPS github.com URL.")
        request = urllib.request.Request(url, headers={"User-Agent":"RabbitHollow-ToolCenter/0.1","Accept":"application/octet-stream"})
        total = 0
        with urllib.request.urlopen(request, timeout=45) as response, destination.open("wb") as output:
            final = urllib.parse.urlsplit(response.geturl())
            if final.scheme != "https" or final.hostname not in {"github.com","release-assets.githubusercontent.com","objects.githubusercontent.com"}:
                raise ValueError("Nepovolený hostitel po přesměrování.")
            while chunk := response.read(CHUNK_SIZE):
                total += len(chunk)
                if total > limit:
                    raise ValueError("Stažený artefakt překročil velikostní limit.")
                output.write(chunk)
            output.flush()
            os.fsync(output.fileno())

class ToolInstaller:
    def __init__(self, registry: ToolRegistry, tools_dir: Path, client=None):
        self.registry = registry
        self.tools_dir = tools_dir.resolve()
        self.client = client or GitHubReleaseClient()

    @staticmethod
    def platform_key() -> str:
        os_name = platform.system().lower()
        machine = platform.machine().lower()
        arch = "arm64" if machine in {"arm64","aarch64"} else "x64" if machine in {"amd64","x86_64"} else None
        if not arch or os_name not in {"windows","linux"}:
            raise RuntimeError(f"Nepodporovaná platforma: {os_name}/{machine}")
        return f"{os_name}_{arch}"

    def install(self, tool_id: str, accept_license: bool = False) -> ToolInstallResult:
        manifest = self.registry.get(tool_id)
        if not accept_license:
            return ToolInstallResult(tool_id=tool_id,status=ToolInstallStatus.FAILED,message="Instalace vyžaduje výslovné potvrzení licence.")
        if manifest.provider != "github" or not manifest.enabled:
            return ToolInstallResult(tool_id=tool_id,status=ToolInstallStatus.FAILED,message="Nástroj není v katalogu schválen k instalaci.")
        key = self.platform_key()
        asset_name = manifest.asset.asset_by_platform.get(key)
        executable_rel = manifest.asset.executable_by_platform.get(key)
        if not asset_name or not executable_rel:
            return ToolInstallResult(tool_id=tool_id,status=ToolInstallStatus.FAILED,message=f"Pro platformu {key} není připravený artefakt.")
        self.tools_dir.mkdir(parents=True,exist_ok=True)
        target = (self.tools_dir / manifest.id / manifest.version).resolve()
        if self.tools_dir not in target.parents:
            raise ValueError("Neplatná cílová cesta.")
        staging = Path(tempfile.mkdtemp(prefix=f".{manifest.id}-",dir=self.tools_dir))
        try:
            release = self.client.release(manifest.repository,manifest.version)
            asset = next((item for item in release.get("assets",[]) if item.get("name")==asset_name),None)
            if not asset:
                raise RuntimeError(f"V připnutém release chybí asset {asset_name}.")
            digest_field = asset.get("digest") or ""
            if not digest_field.startswith("sha256:") or len(digest_field) != 71:
                raise RuntimeError("GitHub release asset nemá použitelný SHA-256 digest; instalace se odmítá.")
            digest_expected = digest_field.split(":",1)[1].lower()
            archive = staging / "download.asset"
            self.client.download(asset["browser_download_url"],archive,manifest.asset.max_bytes)
            digest = hashlib.sha256(archive.read_bytes()).hexdigest()
            if digest != digest_expected:
                raise ValueError("SHA-256 staženého artefaktu nesouhlasí s GitHub release metadata.")
            extracted = staging / "payload"
            extracted.mkdir()
            self._extract(archive,extracted)
            executable = self._safe_file(extracted,executable_rel)
            if not executable.is_file():
                raise FileNotFoundError(f"Release neobsahuje očekávaný executable: {executable_rel}")
            if os.name != "nt":
                executable.chmod(executable.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP)
            target.parent.mkdir(parents=True,exist_ok=True)
            backup = target.with_name(target.name+".previous")
            if backup.exists():
                shutil.rmtree(backup)
            if target.exists():
                target.rename(backup)
            try:
                (extracted / ".rabbithollow-tool.json").write_text(json.dumps({"id":manifest.id,"version":manifest.version,"repository":manifest.repository,"asset":asset_name,"sha256":digest,"license":manifest.license},indent=2),encoding="utf-8")
                extracted.rename(target)
            except Exception:
                if backup.exists() and not target.exists():
                    backup.rename(target)
                raise
            shutil.rmtree(backup,ignore_errors=True)
            installed_executable = self._safe_file(target,executable_rel)
            return ToolInstallResult(tool_id=tool_id,status=ToolInstallStatus.INSTALLED,version=manifest.version,path=str(target),executable=str(installed_executable),sha256=digest,message="Artefakt stažen, ověřen a bezpečně rozbalen. Nástroj zůstává vypnutý pro aktivní testování.")
        except Exception as exc:
            return ToolInstallResult(tool_id=tool_id,status=ToolInstallStatus.FAILED,message=f"Instalace selhala: {type(exc).__name__}: {exc}")
        finally:
            shutil.rmtree(staging,ignore_errors=True)

    @staticmethod
    def _safe_file(root: Path, relative: str) -> Path:
        rel = PurePosixPath(relative.replace("\\","/"))
        if rel.is_absolute() or ".." in rel.parts:
            raise ValueError("Nebezpečná cesta v manifestu.")
        path = (root / Path(*rel.parts)).resolve()
        if root.resolve() not in path.parents:
            raise ValueError("Cesta opouští instalační adresář.")
        return path

    @classmethod
    def _extract(cls, archive: Path, destination: Path) -> None:
        total = 0
        count = 0
        if zipfile.is_zipfile(archive):
            with zipfile.ZipFile(archive) as zf:
                for item in zf.infolist():
                    count += 1
                    if count > 10_000:
                        raise ValueError("Archiv obsahuje příliš mnoho položek.")
                    mode = item.external_attr >> 16
                    if stat.S_ISLNK(mode):
                        raise ValueError("Symbolické odkazy v archivu nejsou povoleny.")
                    target = cls._safe_file(destination,item.filename)
                    if item.is_dir():
                        target.mkdir(parents=True,exist_ok=True); continue
                    total += item.file_size
                    if total > 1_000_000_000:
                        raise ValueError("Rozbalený archiv překročil limit.")
                    target.parent.mkdir(parents=True,exist_ok=True)
                    with zf.open(item) as source, target.open("wb") as output:
                        shutil.copyfileobj(source,output,CHUNK_SIZE)
            return
        if tarfile.is_tarfile(archive):
            with tarfile.open(archive,"r:*") as tf:
                for item in tf:
                    count += 1
                    if count > 10_000:
                        raise ValueError("Archiv obsahuje příliš mnoho položek.")
                    if not (item.isfile() or item.isdir()):
                        raise ValueError("Symlinky, hardlinky a speciální soubory v tar archivu nejsou povoleny.")
                    target = cls._safe_file(destination,item.name)
                    if item.isdir():
                        target.mkdir(parents=True,exist_ok=True); continue
                    total += item.size
                    if total > 1_000_000_000:
                        raise ValueError("Rozbalený archiv překročil limit.")
                    target.parent.mkdir(parents=True,exist_ok=True)
                    stream = tf.extractfile(item)
                    if stream is None:
                        raise ValueError("Nelze číst položku tar archivu.")
                    with stream,target.open("wb") as output:
                        shutil.copyfileobj(stream,output,CHUNK_SIZE)
            return
        # Raw binary/JAR assets are copied as data; never executed by the installer.
        shutil.copy2(archive,destination / "tool-asset")

