import hashlib
import hmac
import json
import os
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path

class HashChainAudit:
    """Single-writer append-only JSONL hash chain with integrity verification."""
    def __init__(self, path: Path):
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self._last_hash = self._recover()

    def _recover(self) -> str:
        previous = "0" * 64
        if not self.path.exists():
            return previous
        with self.path.open("r", encoding="utf-8") as stream:
            for number, line in enumerate(stream, 1):
                try:
                    record = json.loads(line)
                    digest = record.pop("hash")
                    if record.get("previous_hash") != previous:
                        raise ValueError("previous_hash mismatch")
                    canonical = json.dumps(record, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
                    expected = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
                    if not isinstance(digest, str) or not hmac.compare_digest(digest, expected):
                        raise ValueError("record hash mismatch")
                    previous = digest
                except Exception as exc:
                    raise RuntimeError(f"Audit chain je poškozen na řádku {number}.") from exc
        return previous

    def append(self, event: dict) -> str:
        with self._lock:
            if self._last_hash is None:
                raise RuntimeError("Auditní řetězec je po chybě zápisu uzamčen; vyžaduje kontrolu.")
            body = {
                "event_id": str(uuid.uuid4()),
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "previous_hash": self._last_hash,
                "event": event,
            }
            canonical = json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
            digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
            record = {**body, "hash": digest}
            encoded = (json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8")
            descriptor = os.open(self.path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
            try:
                with os.fdopen(descriptor, "ab", closefd=True) as stream:
                    written = stream.write(encoded)
                    if written != len(encoded):
                        raise OSError("Neúplný zápis auditního záznamu.")
                    stream.flush()
                    os.fsync(stream.fileno())
            except Exception:
                self._last_hash = None
                raise
            self._last_hash = digest
            return body["event_id"]
