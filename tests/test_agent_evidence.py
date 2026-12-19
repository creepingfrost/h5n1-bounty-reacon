from pathlib import Path

from rabbithollow.agent_runtime.evidence import EvidenceStore, FindingCandidate, FindingValidator


def candidate(evidence_ids):
    return FindingCandidate(title="Odhalená citlivá konfigurace",
        description="Odpověď serveru obsahuje konfiguraci, která může odhalovat interní údaje.",
        severity="medium", asset="https://example.com", evidence_ids=evidence_ids)


def test_evidence_store_preserves_exact_bytes_and_verifies_hash(tmp_path: Path):
    store = EvidenceStore(tmp_path / "evidence")
    raw = b"HTTP/1.1 200 OK\r\nX-Test: value\r\n\r\nbody\x00"
    record = store.store(raw, source="https://example.com", tool_id="httpx-probe")
    assert record.sha256 == record.evidence_id
    assert store.verify(record.evidence_id) == raw
    assert store.read_record(record.evidence_id).size == len(raw)


def test_evidence_is_content_addressed_and_deduplicated(tmp_path: Path):
    store = EvidenceStore(tmp_path / "evidence")
    first = store.store(b"same", source="https://example.com", tool_id="httpx-probe")
    second = store.store(b"same", source="https://example.com", tool_id="httpx-probe")
    assert first.evidence_id == second.evidence_id


def test_finding_requires_existing_integrity_checked_evidence(tmp_path: Path):
    store = EvidenceStore(tmp_path / "evidence")
    record = store.store(b"raw response", source="https://example.com", tool_id="httpx-probe")
    assessment = FindingValidator(store).assess(candidate([record.evidence_id]))
    assert assessment.status == "needs_review"
    assert assessment.verified_evidence == [record.evidence_id]


def test_finding_without_evidence_is_rejected(tmp_path: Path):
    store = EvidenceStore(tmp_path / "evidence")
    assessment = FindingValidator(store).assess(candidate(["a" * 64]))
    assert assessment.status == "rejected"
    assert assessment.rejected_evidence == ["a" * 64]


def test_tampered_evidence_is_rejected(tmp_path: Path):
    store = EvidenceStore(tmp_path / "evidence")
    record = store.store(b"original", source="https://example.com", tool_id="httpx-probe")
    (tmp_path / "evidence" / f"{record.evidence_id}.bin").write_bytes(b"tampered")
    assessment = FindingValidator(store).assess(candidate([record.evidence_id]))
    assert assessment.status == "rejected"
