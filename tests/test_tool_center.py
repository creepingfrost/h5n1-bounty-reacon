import hashlib
import io
import stat
import tarfile
import zipfile
from pathlib import Path
from types import SimpleNamespace

from rabbithollow.tool_center.installer import ToolInstaller
from rabbithollow.tool_center.schemas import ToolManifest


class FakeReleaseClient:
    def __init__(self, payload: bytes, asset_name: str = "tool.zip", digest: str | None = None):
        self.payload = payload
        self.asset_name = asset_name
        self.digest = digest if digest is not None else hashlib.sha256(payload).hexdigest()

    def release(self, repository: str, tag: str) -> dict:
        return {
            "tag_name": tag,
            "draft": False,
            "prerelease": False,
            "assets": [{
                "name": self.asset_name,
                "digest": f"sha256:{self.digest}",
                "browser_download_url": "https://github.com/vendor/tool/releases/download/v1/tool.zip",
            }],
        }

    def download(self, url: str, destination: Path, limit: int) -> None:
        if len(self.payload) > limit:
            raise ValueError("payload exceeds limit")
        destination.write_bytes(self.payload)


def make_zip(files: dict[str, bytes]) -> bytes:
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w") as archive:
        for name, data in files.items():
            archive.writestr(name, data)
    return stream.getvalue()


def make_symlink_zip() -> bytes:
    stream = io.BytesIO()
    info = zipfile.ZipInfo("bin/link")
    info.create_system = 3
    info.external_attr = (stat.S_IFLNK | 0o777) << 16
    with zipfile.ZipFile(stream, "w") as archive:
        archive.writestr(info, "target")
    return stream.getvalue()


def make_symlink_tar() -> bytes:
    stream = io.BytesIO()
    with tarfile.open(fileobj=stream, mode="w:") as archive:
        info = tarfile.TarInfo("bin/link")
        info.type = tarfile.SYMTYPE
        info.linkname = "target"
        archive.addfile(info)
    return stream.getvalue()


def manifest() -> ToolManifest:
    return ToolManifest.model_validate({
        "id": "demo-tool",
        "name": "Demo",
        "category": "test",
        "provider": "github",
        "repository": "vendor/tool",
        "version": "v1",
        "asset": {
            "asset_by_platform": {"linux_x64": "tool.zip"},
            "artifact_path_by_platform": {"linux_x64": "bin/tool"},
        },
        "license": "MIT",
        "license_url": "https://github.com/vendor/tool/blob/v1/LICENSE",
        "description": "test",
        "installable": True,
    })


def make_installer(tmp_path: Path, payload: bytes, monkeypatch, *, digest: str | None = None):
    registry = SimpleNamespace(get=lambda _tool_id: manifest())
    client = FakeReleaseClient(payload, digest=digest)
    installer = ToolInstaller(registry, tmp_path, client)
    monkeypatch.setattr(installer, "platform_key", lambda: "linux_x64")
    return installer


def test_install_verifies_digest_and_keeps_tool_disabled(tmp_path, monkeypatch):
    payload = make_zip({"bin/tool": b"binary"})
    result = make_installer(tmp_path, payload, monkeypatch).install("demo-tool", accept_license=True)

    assert result.status.value == "installed"
    assert Path(result.artifact_path).read_bytes() == b"binary"
    assert Path(result.artifact_path).stat().st_mode & stat.S_IXUSR
    assert (Path(result.path) / ".rabbithollow-tool.json").is_file()
    assert "zůstává vypnutý" in result.message


def test_install_rejects_digest_mismatch(tmp_path, monkeypatch):
    payload = make_zip({"bin/tool": b"binary"})
    result = make_installer(tmp_path, payload, monkeypatch, digest="0" * 64).install("demo-tool", True)

    assert result.status.value == "failed"
    assert "SHA-256" in result.message


def test_install_rejects_path_traversal(tmp_path, monkeypatch):
    payload = make_zip({"../escape": b"bad", "bin/tool": b"binary"})
    result = make_installer(tmp_path, payload, monkeypatch).install("demo-tool", True)

    assert result.status.value == "failed"
    assert not (tmp_path.parent / "escape").exists()


def test_install_requires_license_acceptance(tmp_path):
    registry = SimpleNamespace(get=lambda _tool_id: manifest())
    result = ToolInstaller(registry, tmp_path, FakeReleaseClient(b"")).install("demo-tool", False)

    assert result.status.value == "failed"
    assert "licence" in result.message.lower()


def test_install_rejects_asset_without_published_digest(tmp_path, monkeypatch):
    class NoDigest(FakeReleaseClient):
        def release(self, repository: str, tag: str) -> dict:
            return {
                "tag_name": tag,
                "draft": False,
                "prerelease": False,
                "assets": [{
                    "name": "tool.zip",
                    "browser_download_url": "https://github.com/vendor/tool/tool.zip",
                }],
            }

    registry = SimpleNamespace(get=lambda _tool_id: manifest())
    installer = ToolInstaller(registry, tmp_path, NoDigest(b""))
    monkeypatch.setattr(installer, "platform_key", lambda: "linux_x64")
    result = installer.install("demo-tool", True)

    assert result.status.value == "failed"
    assert "SHA-256" in result.message


def test_install_rejects_zip_symlink(tmp_path, monkeypatch):
    result = make_installer(tmp_path, make_symlink_zip(), monkeypatch).install("demo-tool", True)

    assert result.status.value == "failed"
    assert "Symbolické odkazy" in result.message


def test_install_rejects_tar_symlink(tmp_path, monkeypatch):
    result = make_installer(tmp_path, make_symlink_tar(), monkeypatch).install("demo-tool", True)

    assert result.status.value == "failed"
    assert "speciální soubory" in result.message


def test_failed_reinstall_preserves_existing_installation(tmp_path, monkeypatch):
    target = tmp_path / "demo-tool" / "v1"
    target.mkdir(parents=True)
    sentinel = target / "keep.txt"
    sentinel.write_text("existing installation", encoding="utf-8")

    payload = make_zip({"../escape": b"bad", "bin/tool": b"binary"})
    result = make_installer(tmp_path, payload, monkeypatch).install("demo-tool", True)

    assert result.status.value == "failed"
    assert sentinel.read_text(encoding="utf-8") == "existing installation"


def test_install_rejects_unavailable_platform(tmp_path):
    registry = SimpleNamespace(get=lambda _tool_id: manifest())
    installer = ToolInstaller(registry, tmp_path, FakeReleaseClient(b""))
    installer.platform_key = lambda: "macos_arm64"

    result = installer.install("demo-tool", True)

    assert result.status.value == "failed"
    assert "Pro platformu macos_arm64" in result.message
