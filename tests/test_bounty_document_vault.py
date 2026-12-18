import base64
import hashlib
import json

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from rabbithollow.bounty_intelligence.api import create_router
from rabbithollow.bounty_intelligence.schemas import DocumentIngestRequest
from rabbithollow.bounty_intelligence.vault import DocumentVault, DocumentVaultError


def test_vault_stores_original_bytes_and_verifiable_metadata(tmp_path):
    payload = b"<html><title>Program rules</title></html>"
    vault = DocumentVault(tmp_path / "vault")

    record = vault.store(
        program_id="demo-program",
        content=payload,
        media_type="text/html",
        source_url="https://example.org/program",
    )

    assert record.sha256 == hashlib.sha256(payload).hexdigest()
    assert record.byte_size == len(payload)
    assert vault.read_original(vault.get("demo-program", record.document_id)) == payload

    metadata_path = tmp_path / "vault" / "demo-program" / "documents" / "metadata" / f"{record.document_id}.json"
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    assert metadata["sha256"] == record.sha256
    assert metadata["source_url"] == "https://example.org/program"


def test_vault_deduplicates_original_bytes_but_keeps_document_records(tmp_path):
    vault = DocumentVault(tmp_path / "vault")
    first = vault.store(program_id="demo-program", content=b"same", media_type="text/plain")
    second = vault.store(program_id="demo-program", content=b"same", media_type="text/plain")

    assert first.document_id != second.document_id
    assert first.sha256 == second.sha256
    assert first.storage_uri == second.storage_uri


def test_vault_rejects_program_path_traversal(tmp_path):
    vault = DocumentVault(tmp_path / "vault")

    with pytest.raises(ValueError, match="program_id"):
        vault.store(program_id="../outside", content=b"data", media_type="text/plain")


def test_vault_detects_modified_original(tmp_path):
    vault = DocumentVault(tmp_path / "vault")
    record = vault.store(program_id="demo-program", content=b"original", media_type="text/plain")
    original_path = tmp_path / "vault" / record.storage_uri
    original_path.write_bytes(b"tampered")

    with pytest.raises(DocumentVaultError, match="integrity"):
        vault.read_original(record)


def test_ingest_schema_rejects_non_https_source():
    with pytest.raises(ValueError):
        DocumentIngestRequest(
            program_id="demo-program",
            source_url="http://example.org/rules",
            media_type="text/plain",
            content_base64=base64.b64encode(b"rules").decode(),
        )


def test_ingest_schema_rejects_unsupported_media_type():
    with pytest.raises(ValueError):
        DocumentIngestRequest(
            program_id="demo-program",
            media_type="application/x-msdownload",
            content_base64=base64.b64encode(b"binary").decode(),
        )


def test_api_ingests_document_and_returns_metadata(tmp_path):
    app = FastAPI()
    app.include_router(create_router(vault_dir=tmp_path / "vault"))
    client = TestClient(app)
    payload = b"official bounty rules"

    response = client.post(
        "/api/bounty/documents",
        json={
            "program_id": "demo-program",
            "source_url": "https://example.org/program",
            "media_type": "text/plain",
            "content_base64": base64.b64encode(payload).decode(),
        },
    )

    assert response.status_code == 201
    body = response.json()
    assert body["sha256"] == hashlib.sha256(payload).hexdigest()
    assert body["byte_size"] == len(payload)

    fetched = client.get(f"/api/bounty/documents/demo-program/{body['document_id']}")
    assert fetched.status_code == 200
    assert fetched.json()["sha256"] == body["sha256"]


def test_api_rejects_malformed_base64(tmp_path):
    app = FastAPI()
    app.include_router(create_router(vault_dir=tmp_path / "vault"))
    response = TestClient(app).post(
        "/api/bounty/documents",
        json={
            "program_id": "demo-program",
            "media_type": "text/plain",
            "content_base64": "%%%not-base64%%%",
        },
    )

    assert response.status_code == 400
    assert "Base64" in response.json()["detail"]


def test_vault_accepts_concurrent_same_digest_create_race(tmp_path, monkeypatch):
    original_create = DocumentVault._atomic_create

    def simulate_race(path, content):
        original_create(path, content)
        if path.parent.name == "sha256":
            raise FileExistsError(path)

    monkeypatch.setattr(DocumentVault, "_atomic_create", staticmethod(simulate_race))
    vault = DocumentVault(tmp_path / "vault")

    record = vault.store(program_id="demo-program", content=b"same bytes", media_type="text/plain")

    assert vault.read_original(record) == b"same bytes"


def test_vault_rejects_symlinked_content_object(tmp_path):
    vault_root = tmp_path / "vault"
    vault = DocumentVault(vault_root)
    payload = b"content"
    digest = hashlib.sha256(payload).hexdigest()
    object_dir = vault_root / "demo-program" / "documents" / "original" / "sha256"
    object_dir.mkdir(parents=True)
    target = object_dir / "real-object"
    target.write_bytes(payload)
    link = object_dir / digest
    try:
        link.symlink_to(target)
    except (OSError, NotImplementedError):
        pytest.skip("Symlinky nejsou v tomto prostředí dostupné")

    with pytest.raises(DocumentVaultError, match="integrity|běžný soubor"):
        vault.store(program_id="demo-program", content=payload, media_type="text/plain")
