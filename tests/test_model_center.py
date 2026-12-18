import json
from pathlib import Path
from fastapi.testclient import TestClient
from rabbithollow.model_center.api import create_app
from rabbithollow.model_center.installer import ModelInstaller
from rabbithollow.model_center.registry import ModelRegistry
from rabbithollow.model_center.schemas import ModelStatus

class FakeDownloader:
    def __init__(self, fail=False): self.fail = fail
    def download(self, repository, revision, destination):
        if self.fail: raise RuntimeError("simulated network failure")
        (destination / "weights.bin").write_bytes(b"weights")
        return destination

def make_registry(tmp_path: Path, artifacts=None):
    path = tmp_path / "models.json"
    path.write_text(json.dumps({"models": [{
        "id": "test-model", "name": "Test", "repository": "org/model", "revision": "1234567",
        "license": "test", "specialization": ["security"], "description": "fixture",
        "artifacts": artifacts or []
    }]}), encoding="utf-8")
    return ModelRegistry(path), path

def test_install_requires_explicit_license(tmp_path):
    registry, _ = make_registry(tmp_path)
    result = ModelInstaller(registry, tmp_path / "models", FakeDownloader()).install("test-model")
    assert result.status == ModelStatus.FAILED
    assert "potvrzení licence" in result.message

def test_install_stages_and_writes_provenance_marker(tmp_path):
    registry, _ = make_registry(tmp_path)
    result = ModelInstaller(registry, tmp_path / "models", FakeDownloader()).install("test-model", True)
    assert result.status == ModelStatus.DOWNLOADED
    assert (tmp_path / "models" / "test-model" / ".rabbithollow-model.json").is_file()

def test_install_rejects_hash_mismatch(tmp_path):
    registry, _ = make_registry(tmp_path, [{"filename": "weights.bin", "sha256": "0" * 64}])
    result = ModelInstaller(registry, tmp_path / "models", FakeDownloader()).install("test-model", True)
    assert result.status == ModelStatus.FAILED
    assert "SHA-256" in result.message
    assert not (tmp_path / "models" / "test-model").exists()

def test_download_failure_leaves_no_partial_install(tmp_path):
    registry, _ = make_registry(tmp_path)
    result = ModelInstaller(registry, tmp_path / "models", FakeDownloader(True)).install("test-model", True)
    assert result.status == ModelStatus.FAILED
    assert not (tmp_path / "models" / "test-model").exists()

def test_api_lists_catalog_and_honors_license_gate(tmp_path):
    registry, path = make_registry(tmp_path)
    manager = ModelInstaller(registry, tmp_path / "models", FakeDownloader())
    client = TestClient(create_app(path, tmp_path / "models", manager))
    assert client.get("/api/models").status_code == 200
    response = client.post("/api/models/install", json={"model_id": "test-model", "accept_license": False})
    assert response.status_code == 200
    assert response.json()["status"] == "failed"
