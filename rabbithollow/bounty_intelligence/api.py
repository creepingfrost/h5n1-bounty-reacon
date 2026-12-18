import os
from pathlib import Path

from fastapi import APIRouter, HTTPException

from .schemas import DocumentIngestRequest
from .vault import DocumentVault, DocumentVaultError


def create_router(vault_dir: Path | None = None, vault: DocumentVault | None = None) -> APIRouter:
    root = Path(__file__).resolve().parents[2]
    vault_dir = vault_dir or Path(os.getenv("RH_BOUNTY_VAULT_DIR", Path.home() / ".rabbithollow" / "bounty-vault"))
    manager = vault or DocumentVault(vault_dir)
    router = APIRouter(prefix="/api/bounty", tags=["bounty-intelligence"])

    @router.post("/documents", status_code=201)
    def ingest_document(request: DocumentIngestRequest):
        try:
            content = request.decoded_content()
            record = manager.store(
                program_id=request.program_id,
                source_url=request.source_url,
                media_type=request.media_type,
                content=content,
            )
        except (ValueError, DocumentVaultError) as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        return record.model_dump(mode="json")

    @router.get("/documents/{program_id}/{document_id}")
    def get_document(program_id: str, document_id: str):
        try:
            record = manager.get(program_id, document_id)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        except (ValueError, DocumentVaultError) as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        return record.model_dump(mode="json")

    return router
