import hashlib
import json
import os
import re
import tempfile
import uuid
from datetime import datetime, timezone
from pathlib import Path

from .schemas import DocumentRecord, MAX_DOCUMENT_BYTES

_PROGRAM_ID = re.compile(r"^[a-z0-9][a-z0-9._-]{1,63}$")
_DOCUMENT_ID = re.compile(r"^[0-9a-f]{32}$")


class DocumentVaultError(RuntimeError):
    pass


class DocumentVault:
    """Append-only local storage for original bounty documents.

    This MVP stores supplied bytes only. It does not fetch URLs, execute content,
    parse documents, or approve policy/scope.
    """

    def __init__(self, root: Path):
        self.root = Path(root).expanduser().resolve()
        self.root.mkdir(parents=True, exist_ok=True)

    def store(
        self,
        *,
        program_id: str,
        content: bytes,
        media_type: str,
        source_url: str | None = None,
    ) -> DocumentRecord:
        if not isinstance(program_id, str) or not _PROGRAM_ID.fullmatch(program_id):
            raise ValueError("Neplatné program_id")
        if not isinstance(content, bytes) or not content:
            raise ValueError("Dokument musí obsahovat neprázdné bytes")
        if len(content) > MAX_DOCUMENT_BYTES:
            raise ValueError("Dokument překračuje limit 10 MiB")

        program_root = self._inside_root(self.root / program_id)
        originals = self._inside_root(program_root / "documents" / "original" / "sha256")
        metadata_dir = self._inside_root(program_root / "documents" / "metadata")
        originals.mkdir(parents=True, exist_ok=True)
        metadata_dir.mkdir(parents=True, exist_ok=True)
        # Re-check after directory creation to catch pre-existing symlinked parents.
        originals = self._inside_root(originals)
        metadata_dir = self._inside_root(metadata_dir)

        digest = hashlib.sha256(content).hexdigest()
        original_path = self._inside_root(originals / digest)
        if original_path.exists():
            self._verify_existing_original(original_path, digest)
        else:
            try:
                self._atomic_create(original_path, content)
            except FileExistsError:
                # A concurrent ingest may have created the same digest after our exists check.
                self._verify_existing_original(original_path, digest)

        document_id = uuid.uuid4().hex
        record = DocumentRecord(
            document_id=document_id,
            program_id=program_id,
            source_url=source_url,
            retrieved_at=datetime.now(timezone.utc),
            media_type=media_type,
            byte_size=len(content),
            sha256=digest,
            storage_uri=original_path.relative_to(self.root).as_posix(),
        )
        metadata_path = self._inside_root(metadata_dir / f"{document_id}.json")
        encoded = json.dumps(record.model_dump(mode="json"), ensure_ascii=False, indent=2).encode("utf-8")
        self._atomic_create(metadata_path, encoded)
        return record

    def get(self, program_id: str, document_id: str) -> DocumentRecord:
        if not isinstance(program_id, str) or not _PROGRAM_ID.fullmatch(program_id):
            raise ValueError("Neplatné program_id")
        if not isinstance(document_id, str) or not _DOCUMENT_ID.fullmatch(document_id):
            raise ValueError("Neplatné document_id")
        metadata_path = self._inside_root(
            self.root / program_id / "documents" / "metadata" / f"{document_id}.json"
        )
        try:
            payload = json.loads(metadata_path.read_text(encoding="utf-8"))
        except FileNotFoundError as exc:
            raise KeyError("Dokument nebyl nalezen") from exc
        record = DocumentRecord.model_validate(payload)
        if record.program_id != program_id or record.document_id != document_id:
            raise DocumentVaultError("Metadata dokumentu neodpovídají požadované identitě")
        content_path = self._inside_root(self.root / record.storage_uri)
        if not content_path.is_file():
            raise DocumentVaultError("Originální dokument chybí")
        return record

    def read_original(self, record: DocumentRecord) -> bytes:
        path = self._inside_root(self.root / record.storage_uri)
        content = path.read_bytes()
        if len(content) != record.byte_size or hashlib.sha256(content).hexdigest() != record.sha256:
            raise DocumentVaultError("Originální dokument neprošel kontrolou integrity")
        return content

    def _inside_root(self, path: Path) -> Path:
        candidate = Path(os.path.abspath(path))
        try:
            relative = candidate.relative_to(self.root)
        except ValueError as exc:
            raise ValueError("Cesta opouští kořen Document Vault") from exc

        # Reject symlinks in every existing path component instead of silently
        # resolving them; otherwise a content-addressed path could hide a link.
        current = self.root
        for part in relative.parts:
            current = current / part
            if current.is_symlink():
                raise ValueError("Symbolické odkazy v cestě Document Vault nejsou povoleny")

        resolved = candidate.resolve()
        if resolved != self.root and self.root not in resolved.parents:
            raise ValueError("Cesta opouští kořen Document Vault")
        return candidate

    @staticmethod
    def _verify_existing_original(path: Path, expected_digest: str) -> None:
        if path.is_symlink() or not path.is_file():
            raise DocumentVaultError("Existující content-addressed objekt není běžný soubor")
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected_digest:
            raise DocumentVaultError("Existující content-addressed objekt neprošel kontrolou integrity")

    @staticmethod
    def _atomic_create(path: Path, content: bytes) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.exists():
            raise FileExistsError(path)
        fd, temporary_name = tempfile.mkstemp(prefix=".rh-vault-", dir=path.parent)
        temporary = Path(temporary_name)
        try:
            with os.fdopen(fd, "wb") as stream:
                stream.write(content)
                stream.flush()
                os.fsync(stream.fileno())
            # Hard-link gives create-only semantics: never overwrite an existing object.
            try:
                os.link(temporary, path)
            except FileExistsError:
                raise
            except OSError:
                # On filesystems without hard-link support, fail closed rather than overwrite.
                raise DocumentVaultError("Souborový systém nepodporuje bezpečné create-only uložení")
        finally:
            temporary.unlink(missing_ok=True)
