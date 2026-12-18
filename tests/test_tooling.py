import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
import pytest
from rabbithollow.tooling.audit import HashChainAudit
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

def test_scope_rejects_unlisted_domain():
    with pytest.raises(ScopeDenied):
        ScopeGuardian(public_resolver).authorize(req("evil.example.net"), grant())

def test_scope_rejects_private_dns_resolution():
    def private(host, port, type):
        return [(None, None, None, None, ("127.0.0.1", port))]
    with pytest.raises(ScopeDenied):
        ScopeGuardian(private).authorize(req(), grant())

def test_scope_rejects_expired_grant():
    expired = grant(expires_at=datetime.now(timezone.utc)-timedelta(seconds=1))
    with pytest.raises(ScopeDenied):
        ScopeGuardian(public_resolver).authorize(req(), expired)

def test_scope_rejects_unapproved_tool():
    with pytest.raises(ScopeDenied):
        ScopeGuardian(public_resolver).authorize(req(tool_id="nmap"), grant())

def test_audit_hash_chain_detects_tampering(tmp_path: Path):
    path = tmp_path / "audit.jsonl"
    audit = HashChainAudit(path)
    audit.append({"event": "one"})
    audit.append({"event": "two"})
    HashChainAudit(path)
    text = path.read_text().replace('"event": "two"', '"event": "tampered"')
    path.write_text(text)
    with pytest.raises(RuntimeError):
        HashChainAudit(path)
