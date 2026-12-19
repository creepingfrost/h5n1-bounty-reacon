import os
from pathlib import Path

from fastapi import APIRouter, HTTPException

from .registry import CryptoToolRegistry, CryptoCatalogError


def create_router(registry_path: Path | None = None) -> APIRouter:
    root = Path(__file__).resolve().parents[2]
    path = registry_path or Path(os.getenv("RH_CRYPTO_TOOL_REGISTRY", root / "config" / "crypto-tools.json"))
    registry = CryptoToolRegistry(path)
    router = APIRouter(prefix="/api/crypto-lab", tags=["crypto-security-lab"])

    @router.get("/tools")
    def list_tools():
        return [tool.model_dump(mode="json") for tool in registry.list()]

    @router.get("/tools/{tool_id}")
    def get_tool(tool_id: str):
        try:
            return registry.get(tool_id).model_dump(mode="json")
        except CryptoCatalogError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

    @router.get("/profiles")
    def list_profiles():
        return [
            {"id":"smart-contract-audit","name":"Smart Contract Audit","tools":["slither","mythril","foundry"],"target_policy":"local_source_or_local_fork"},
            {"id":"contract-fuzzing","name":"Contract Fuzzing","tools":["foundry","echidna","medusa"],"target_policy":"local_source_or_local_fork"},
            {"id":"crypto-api-audit","name":"Crypto API Audit","tools":["schemathesis"],"target_policy":"explicit_authorized_scope"}
        ]

    return router
