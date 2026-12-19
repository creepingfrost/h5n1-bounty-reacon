import asyncio
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
import pytest
from rabbithollow.tooling.audit import HashChainAudit
from rabbithollow.tooling.gateway import ToolGateway
from rabbithollow.tooling.contracts import ScopeGrant, ToolRequest
from rabbithollow.tooling.scope_guardian import ScopeDenied, ScopeGuardian

def grant(**overrides):
    data = dict(program_id="demo", snapshot_sha256="a"*64, exact_domains=["example.com"],
                wildcard_domains=[], allowed_tools=["httpx-probe"],
                expires_at=datetime.now(timezone.utc)+timedelta(minutes=10), authorization_id="auth-demo")
    data.update(overrides)
    return ScopeGrant(**data)

def req(target="example.com", **overrides):
    data = dict(session_id="session-1", tool_id="httpx-probe", target=target,
                operation="metadata-probe", parameters={}, timeout_seconds=10)
    data.update(overrides)
    return ToolRequest(**data)

def public_resolver(host, port, type):
    return [(None, None, None, None, ("93.184.216.34", port))]

def test_scope_accepts_exact_domain_and_public_resolution():
    assert ScopeGuardian(public_resolver).authorize(req(), grant()) == "example.com"

def test_scope_accepts_explicit_wildcard_subdomain_only():
    guardian = ScopeGuardian(public_resolver)
    policy = grant(wildcard_domains=["*.example.net"])
    assert guardian.authorize(req("api.example.net"), policy) == "api.example.net"
    with pytest.raises(ScopeDenied):
        guardian.authorize(req("example.net"), policy)

def test_scope_rejects_malformed_wildcard():
    with pytest.raises(ScopeDenied):
        ScopeGuardian(public_resolver).authorize(req(), grant(wildcard_domains=["*example.com"]))

def test_scope_rejects_wildcard_in_exact_list():
    with pytest.raises(ScopeDenied):
        ScopeGuardian(public_resolver).authorize(req(), grant(exact_domains=["*.example.com"]))

def test_scope_rejects_unlisted_domain():
    with pytest.raises(ScopeDenied):
        ScopeGuardian(public_resolver).authorize(req("evil.example.net"), grant())

def test_scope_rejects_private_dns_resolution():
    def private(host, port, type):
        return [(None, None, None, None, ("127.0.0.1", port))]
    with pytest.raises(ScopeDenied):
        ScopeGuardian(private).authorize(req(), grant())

def test_scope_rejects_mixed_public_and_private_dns_answers():
    def mixed(host, port, type):
        return [(None, None, None, None, ("93.184.216.34", port)),
                (None, None, None, None, ("10.0.0.4", port))]
    with pytest.raises(ScopeDenied):
        ScopeGuardian(mixed).authorize(req(), grant())

def test_scope_rejects_expired_grant():
    expired = grant(expires_at=datetime.now(timezone.utc)-timedelta(seconds=1))
    with pytest.raises(ScopeDenied):
        ScopeGuardian(public_resolver).authorize(req(), expired)

def test_scope_rejects_naive_expiry():
    with pytest.raises(ScopeDenied):
        ScopeGuardian(public_resolver).authorize(req(), grant(expires_at=datetime.now()))

def test_scope_rejects_unapproved_tool():
    with pytest.raises(ScopeDenied):
        ScopeGuardian(public_resolver).authorize(req(tool_id="nmap"), grant())

def test_scope_rejects_credentials_and_fragments():
    guardian = ScopeGuardian(public_resolver)
    with pytest.raises(ScopeDenied):
        guardian.authorize(req("https://user:pass@example.com"), grant())
    with pytest.raises(ScopeDenied):
        guardian.authorize(req("https://example.com/#fragment"), grant())

def test_scope_rejects_non_http_scheme():
    with pytest.raises(ScopeDenied):
        ScopeGuardian(public_resolver).authorize(req("ftp://example.com"), grant())

@pytest.mark.parametrize("target", [
    "https://example.com/admin", "https://example.com/?next=other",
    "https://example.com:8443", "https://example.com:invalid"
])
def test_scope_rejects_path_query_and_nonstandard_port(target):
    with pytest.raises(ScopeDenied):
        ScopeGuardian(public_resolver).authorize(req(target), grant())

def test_scope_rejects_invalid_dns_address():
    def invalid(host, port, type):
        return [(None, None, None, None, ("not-an-ip", port))]
    with pytest.raises(ScopeDenied):
        ScopeGuardian(invalid).authorize(req(), grant())

def test_audit_hash_chain_detects_tampering(tmp_path: Path):
    path = tmp_path / "audit.jsonl"
    audit = HashChainAudit(path)
    audit.append({"event": "one"})
    audit.append({"event": "two"})
    HashChainAudit(path)
    records = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    records[1]["event"]["event"] = "tampered"
    path.write_text(
        "".join(json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n" for record in records),
        encoding="utf-8",
    )
    with pytest.raises(RuntimeError):
        HashChainAudit(path)

def test_audit_chain_refuses_malformed_line(tmp_path: Path):
    path = tmp_path / "audit.jsonl"
    path.write_text('{"broken": true}\n')
    with pytest.raises(RuntimeError):
        HashChainAudit(path)

def test_audit_chain_serializes_concurrent_threads(tmp_path: Path):
    from concurrent.futures import ThreadPoolExecutor
    path = tmp_path / "audit.jsonl"
    audit = HashChainAudit(path)
    with ThreadPoolExecutor(max_workers=8) as pool:
        list(pool.map(lambda index: audit.append({"index": index}), range(40)))
    recovered = HashChainAudit(path)
    assert recovered._last_hash == audit._last_hash

@pytest.mark.asyncio
async def test_gateway_reader_bounds_captured_output(monkeypatch):
    monkeypatch.setattr(ToolGateway, "OUTPUT_LIMIT", 32)
    stream = asyncio.StreamReader()
    stream.feed_data(b"x" * 100)
    stream.feed_eof()
    result = await ToolGateway._read_bounded(stream)
    assert result.startswith(b"x" * 32)
    assert result.endswith(b"[OUTPUT TRUNCATED]")
    assert len(result) < 64

def test_audit_instance_fails_closed_after_write_error(tmp_path: Path, monkeypatch):
    import rabbithollow.tooling.audit as audit_module
    audit = HashChainAudit(tmp_path / "audit.jsonl")
    def fail_fsync(_fd):
        raise OSError("simulated disk failure")
    monkeypatch.setattr(audit_module.os, "fsync", fail_fsync)
    with pytest.raises(OSError):
        audit.append({"event": "will-fail"})
    with pytest.raises(RuntimeError):
        audit.append({"event": "must-not-continue"})
