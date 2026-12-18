import hashlib
import json
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path

class HashChainAudit:
    """Append-only JSONL hash chain; corruption is detected and never silently skipped."""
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
                    expected = hashlib.sha256(canonical.encode()).hexdigest()
                    if digest != expected:
                        raise ValueError("record hash mismatch")
                    previous = digest
                except Exception as exc:
                    raise RuntimeError(f"Audit chain je poškozen na řádku {number}.") from exc
        return previous

    def append(self, event: dict) -> str:
        with self._lock:
            body = {
                "event_id": str(uuid.uuid4()),
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "previous_hash": self._last_hash,
                "event": event,
            }
            canonical = json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
            digest = hashlib.sha256(canonical.encode()).hexdigest()
            record = {**body, "hash": digest}
            with self.path.open("a", encoding="utf-8") as stream:
                stream.write(json.dumps(record, ensure_ascii=False) + "\n")
                stream.flush()
            self._last_hash = digest
            return body["event_id"]
