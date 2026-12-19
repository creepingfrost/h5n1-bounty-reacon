"""Content-addressed evidence storage and conservative finding validation."""
from __future__ import annotations

import hashlib
import json
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class EvidenceRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")
    evidence_id: str = Field(pattern=r"^[a-f0-9]{64}$")
    sha256: str = Field(pattern=r"^[a-f0-9]{64}$")
    size: int = Field(ge=0)
    media_type: str = Field(default="application/octet-stream", max_length=128)
    source: str = Field(min_length=1, max_length=2048)
    tool_id: str = Field(min_length=1, max_length=64)
    collected_at: datetime


class FindingCandidate(BaseModel):
    """Untrusted hypothesis. Evidence linkage never implies confirmed validity."""
    model_config = ConfigDict(extra="forbid")
    title: str = Field(min_length=8, max_length=200)
    description: str = Field(min_length=20, max_length=8000)
    severity: Literal["info", "low", "medium", "high", "critical"]
    asset: str = Field(min_length=1, max_length=2048)
    evidence_ids: list[str] = Field(min_length=1, max_length=20)


class FindingAssessment(BaseModel):
    model_config = ConfigDict(extra="forbid")
    candidate: FindingCandidate
    status: Literal["needs_review", "rejected"]
    verified_evidence: list[str] = Field(default_factory=list)
    rejected_evidence: list[str] = Field(default_factory=list)
    reason: str


class EvidenceStore:
    """Immutable content-addressed byte store; writes never overwrite existing evidence."""
    def __init__(self, root: Path):
        self.root = root.expanduser().resolve()
        self.root.mkdir(parents=True, exist_ok=True)

    def store(self, content: bytes, *, source: str, tool_id: str,
              media_type: str = "application/octet-stream") -> EvidenceRecord:
        if not isinstance(content, bytes):
            raise TypeError("Evidence musí být přesné bajty.")
        if not source or len(source) > 2048 or not tool_id or len(tool_id) > 64:
            raise ValueError("Neplatná evidence provenance.")
        digest = hashlib.sha256(content).hexdigest()
        payload_path = self.root / f"{digest}.bin"
        metadata_path = self.root / f"{digest}.json"
        if payload_path.exists():
            if self.verify(digest) is None:
                raise RuntimeError("Existující evidence neprošla kontrolou integrity.")
            return self.read_record(digest)

        record = EvidenceRecord(evidence_id=digest, sha256=digest, size=len(content),
                                media_type=media_type, source=source, tool_id=tool_id,
                                collected_at=datetime.now(timezone.utc))
        # Exclusive creation prevents accidental replacement of an existing artifact.
        descriptor = os.open(payload_path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        try:
            with os.fdopen(descriptor, "wb") as stream:
                stream.write(content)
                stream.flush()
                os.fsync(stream.fileno())
        except Exception:
            payload_path.unlink(missing_ok=True)
            raise
        encoded = record.model_dump_json().encode("utf-8")
        fd, temporary = tempfile.mkstemp(prefix=".metadata-", dir=self.root)
        try:
            with os.fdopen(fd, "wb") as stream:
                stream.write(encoded)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary, metadata_path)
        except Exception:
            Path(temporary).unlink(missing_ok=True)
            payload_path.unlink(missing_ok=True)
            raise
        return record

    def verify(self, evidence_id: str) -> bytes | None:
        if len(evidence_id) != 64 or any(ch not in "0123456789abcdef" for ch in evidence_id):
            return None
        path = self.root / f"{evidence_id}.bin"
        try:
            content = path.read_bytes()
        except OSError:
            return None
        return content if hashlib.sha256(content).hexdigest() == evidence_id else None

    def read_record(self, evidence_id: str) -> EvidenceRecord:
        if len(evidence_id) != 64 or any(ch not in "0123456789abcdef" for ch in evidence_id):
            raise ValueError("Neplatné ID evidence.")
        path = self.root / f"{evidence_id}.json"
        record = EvidenceRecord.model_validate_json(path.read_text(encoding="utf-8"))
        if record.evidence_id != evidence_id or record.sha256 != evidence_id:
            raise RuntimeError("Metadata evidence neodpovídají ID.")
        return record


class FindingValidator:
    """Checks provenance and byte integrity; human review remains mandatory."""
    def __init__(self, evidence: EvidenceStore):
        self.evidence = evidence

    def assess(self, candidate: FindingCandidate) -> FindingAssessment:
        valid: list[str] = []
        invalid: list[str] = []
        for evidence_id in candidate.evidence_ids:
            try:
                record = self.evidence.read_record(evidence_id)
                content = self.evidence.verify(evidence_id)
                if content is None or len(content) != record.size:
                    invalid.append(evidence_id)
                else:
                    valid.append(evidence_id)
            except (OSError, ValueError, RuntimeError):
                invalid.append(evidence_id)
        if invalid or not valid:
            return FindingAssessment(candidate=candidate, status="rejected",
                                     verified_evidence=valid, rejected_evidence=invalid,
                                     reason="Evidence chybí nebo neprošla kontrolou integrity.")
        return FindingAssessment(candidate=candidate, status="needs_review",
                                 verified_evidence=valid,
                                 reason="Evidence je integritně ověřena; obsah a dopad musí potvrdit člověk.")
