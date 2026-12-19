import json
from pathlib import Path

import pytest

from rabbithollow.crypto_lab.registry import CryptoCatalogError, CryptoToolRegistry


ROOT = Path(__file__).resolve().parents[1]


def test_crypto_catalog_loads_open_source_tools():
    registry = CryptoToolRegistry(ROOT / "config" / "crypto-tools.json")
    tools = registry.list()

    assert {tool.id for tool in tools} == {"slither", "echidna", "medusa", "foundry", "mythril", "schemathesis"}
    assert all(tool.execution_mode == "container_required" for tool in tools)
    assert all(tool.license and tool.license_url.startswith("https://") for tool in tools)


def test_crypto_catalog_rejects_duplicate_ids(tmp_path):
    payload = {"tools": [
        {"id":"duplicate","name":"A","category":"test","repository":"owner/repo","license":"MIT","license_url":"https://example.org/license","description":"test","capabilities":["test"],"execution_mode":"container_required","availability":"catalog_only","target_policy":"local_source_only"},
        {"id":"duplicate","name":"B","category":"test","repository":"owner/repo2","license":"MIT","license_url":"https://example.org/license","description":"test","capabilities":["test"],"execution_mode":"container_required","availability":"catalog_only","target_policy":"local_source_only"}
    ]}
    path = tmp_path / "catalog.json"
    path.write_text(json.dumps(payload), encoding="utf-8")

    with pytest.raises(CryptoCatalogError, match="duplicitní"):
        CryptoToolRegistry(path)


def test_crypto_catalog_rejects_non_container_tool(tmp_path):
    payload = json.loads((ROOT / "config" / "crypto-tools.json").read_text(encoding="utf-8"))
    payload["tools"][0]["execution_mode"] = "host"
    path = tmp_path / "catalog.json"
    path.write_text(json.dumps(payload), encoding="utf-8")

    with pytest.raises(CryptoCatalogError):
        CryptoToolRegistry(path)


def test_crypto_lab_api_exposes_catalog_and_profiles():
    from fastapi import FastAPI
    from fastapi.testclient import TestClient
    from rabbithollow.crypto_lab.api import create_router

    app = FastAPI()
    app.include_router(create_router(ROOT / "config" / "crypto-tools.json"))
    client = TestClient(app)

    tools_response = client.get("/api/crypto-lab/tools")
    assert tools_response.status_code == 200
    assert len(tools_response.json()) == 6

    profile_response = client.get("/api/crypto-lab/profiles")
    assert profile_response.status_code == 200
    assert {item["id"] for item in profile_response.json()} == {
        "smart-contract-audit", "contract-fuzzing", "crypto-api-audit"
    }

    assert client.get("/api/crypto-lab/tools/not-installed").status_code == 404
