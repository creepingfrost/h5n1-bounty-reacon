from datetime import datetime, timezone
import pytest
from rabbithollow.probes.engine import ProbeEngine, ProbeKind, ProbeObservation


def obs(kind, data):
    return ProbeObservation(kind=kind, target="example.com", data=data)


def test_http_probe_detects_missing_headers_and_server_banner():
    findings = ProbeEngine().analyze(obs(ProbeKind.HTTP, {"headers": {"Server": "nginx"}}))
    ids = {item.probe_id for item in findings}
    assert {"http.missing-hsts", "http.missing-csp", "http.missing-nosniff", "http.server-disclosure"} <= ids


def test_tls_probe_detects_expired_and_legacy_protocol():
    findings = ProbeEngine().analyze(obs(ProbeKind.TLS, {"expired": True, "expires_at": "2020-01-01", "protocol": "TLSv1.1"}))
    assert {item.probe_id for item in findings} == {"tls.expired", "tls.legacy-protocol"}


def test_api_probe_keeps_missing_security_as_candidate():
    findings = ProbeEngine().analyze(obs(ProbeKind.API, {"operations_without_security": ["GET /profile"]}))
    assert findings[0].status == "candidate"
    assert findings[0].severity == "medium"


def test_dns_dangling_cname_requires_manual_validation():
    findings = ProbeEngine().analyze(obs(ProbeKind.DNS, {"dangling_cname": True, "records": {"CNAME": ["old.example.net"]}}))
    assert findings[0].confidence < .7
    assert "ruční" in findings[0].description


def test_probe_rejects_naive_timestamp():
    with pytest.raises(ValueError):
        ProbeObservation(kind=ProbeKind.HTTP, target="example.com", observed_at=datetime.now(), data={})


def test_probe_rejects_unknown_fields():
    with pytest.raises(ValueError):
        ProbeObservation(kind=ProbeKind.HTTP, target="example.com", data={}, execute=True)
