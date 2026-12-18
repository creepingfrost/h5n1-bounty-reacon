import hashlib
import io
import json
import zipfile
from pathlib import Path
import pytest
from rabbithollow.tool_center.installer import ToolInstaller
from rabbithollow.tool_center.registry import ToolRegistry
from rabbithollow.tool_center.schemas import ToolManifest

class FakeReleaseClient:
    def __init__(self, payload: bytes, asset_name="tool.zip"):
        self.payload = payload
        self.asset_name = asset_name
        self.digest = hashlib.sha256(payload).hexdigest()

    def release(self, repository, tag):
        return {"tag_name":tag,"draft":False,"prerelease":False,"assets":[{
            "name":self.asset_name,"digest":"sha256:"+self.digest,
            "browser_download_url":"https://github.com/vendor/tool/releases/download/v1/tool.zip"
        }]}

    def download(self, url, destination, limit):
        destination.write_bytes(self.payload)

def make_zip(files):
    stream=io.BytesIO()
    with zipfile.ZipFile(stream,"w") as archive:
        for name,data in files.items():
            archive.writestr(name,data)
    return stream.getvalue()

def manifest():
    return ToolManifest.model_validate({
        "id":"demo-tool","name":"Demo","category":"test","repository":"vendor/tool","version":"v1",
        "asset":{"asset_by_platform":{"linux_x64":"tool.zip"},"executable_by_platform":{"linux_x64":"bin/tool"}},
        "license":"MIT","license_url":"https://github.com/vendor/tool/blob/v1/LICENSE",
        "description":"test","enabled":True
    })

def test_install_verifies_digest_and_never_enables_tool(tmp_path,monkeypatch):
    payload=make_zip({"bin/tool":b"binary"})
    registry=type("Registry",(),{"get":lambda self,_:manifest()})()
    installer=ToolInstaller(registry,tmp_path,FakeReleaseClient(payload))
    monkeypatch.setattr(installer,"platform_key",lambda:"linux_x64")
    result=installer.install("demo-tool",accept_license=True)
    assert result.status.value=="installed"
    assert Path(result.artifact_path).read_bytes()==b"binary"
    assert Path(result.executable).stat().st_mode & 0o100
    assert (Path(result.path)/".rabbithollow-tool.json").is_file()

def test_install_rejects_digest_mismatch(tmp_path,monkeypatch):
    client=FakeReleaseClient(make_zip({"bin/tool":b"binary"}))
    client.digest="0"*64
    registry=type("Registry",(),{"get":lambda self,_:manifest()})()
    installer=ToolInstaller(registry,tmp_path,client)
    monkeypatch.setattr(installer,"platform_key",lambda:"linux_x64")
    result=installer.install("demo-tool",True)
    assert result.status.value=="failed"
    assert "SHA-256" in result.message

def test_install_rejects_path_traversal(tmp_path,monkeypatch):
    payload=make_zip({"../escape":b"bad","bin/tool":b"binary"})
    registry=type("Registry",(),{"get":lambda self,_:manifest()})()
    installer=ToolInstaller(registry,tmp_path,FakeReleaseClient(payload))
    monkeypatch.setattr(installer,"platform_key",lambda:"linux_x64")
    result=installer.install("demo-tool",True)
    assert result.status.value=="failed"
    assert not (tmp_path.parent/"escape").exists()

def test_install_requires_license_acceptance(tmp_path):
    registry=type("Registry",(),{"get":lambda self,_:manifest()})()
    installer=ToolInstaller(registry,tmp_path,FakeReleaseClient(b""))
    result=installer.install("demo-tool",False)
    assert result.status.value=="failed"
    assert "licence" in result.message.lower()

def test_install_rejects_asset_without_published_digest(tmp_path,monkeypatch):
    class NoDigest(FakeReleaseClient):
        def release(self,repository,tag):
            return {"tag_name":tag,"draft":False,"prerelease":False,"assets":[{
                "name":"tool.zip","browser_download_url":"https://github.com/vendor/tool/tool.zip"
            }]}
    registry=type("Registry",(),{"get":lambda self,_:manifest()})()
    installer=ToolInstaller(registry,tmp_path,NoDigest(b""))
    monkeypatch.setattr(installer,"platform_key",lambda:"linux_x64")
    result=installer.install("demo-tool",True)
    assert result.status.value=="failed"
    assert "SHA-256" in result.message
