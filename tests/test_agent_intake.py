import pytest

from rabbithollow.agent_runtime.intake import classify_target, parse_chat_intake


@pytest.mark.parametrize(("value", "kind", "authorization"), [
    ("https://example.com/security", "url", "explicit_authorized_scope"),
    ("example.com", "domain", "explicit_authorized_scope"),
    ("203.0.113.10", "ip", "explicit_ip_scope_and_egress_policy"),
    ("/tmp/audit-target", "local_path", "user_selected_local_file_or_folder"),
    ("./contracts", "local_path", "user_selected_local_file_or_folder"),
    ("C:\\work\\wallet-app", "local_path", "user_selected_local_file_or_folder"),
])
def test_classifies_targets_without_executing_them(value, kind, authorization):
    result = classify_target(value)
    assert result.kind == kind
    assert result.authorization == authorization


def test_rejects_credential_bearing_url():
    with pytest.raises(ValueError, match="přihlašovací"):
        classify_target("https://user:secret@example.com")


def test_chat_intake_extracts_multiple_targets_and_deduplicates():
    targets = parse_chat_intake("Prověř https://example.com/app a také example.com a 203.0.113.10")
    assert [(item.kind, item.value) for item in targets] == [
        ("url", "https://example.com/app"),
        ("ip", "203.0.113.10"),
    ]


def test_chat_intake_does_not_treat_arbitrary_text_as_target():
    assert parse_chat_intake("Zkontroluj mi bezpečnost peněženky") == []


def test_chat_intake_api_returns_authorization_gate_without_execution():
    from datetime import datetime, timedelta, timezone
    from fastapi import FastAPI
    from fastapi.testclient import TestClient
    from rabbithollow.agent_runtime.api import create_router
    from rabbithollow.agent_runtime.runtime import AgentRuntime
    from rabbithollow.tooling.contracts import ScopeGrant

    class Model:
        async def propose(self, *, objective, context):
            raise AssertionError("preview must not call model inference")

    class Audit:
        def append(self, event):
            return "audit-1"

    class Gateway:
        audit = Audit()

    grant = ScopeGrant(
        program_id="demo", snapshot_sha256="a" * 64, exact_domains=["example.com"],
        allowed_tools=["httpx-probe"],
        expires_at=datetime.now(timezone.utc) + timedelta(hours=1),
        authorization_id="auth-demo",
    )
    runtime = AgentRuntime(Model(), Gateway(), {"s1": grant})
    app = FastAPI()
    app.include_router(create_router(runtime))
    response = TestClient(app).post("/api/agent/intake/preview", json={
        "session_id": "s1",
        "message": "Otestuj https://example.com a IP 203.0.113.10",
    })

    assert response.status_code == 200
    payload = response.json()
    assert payload["execution_started"] is False
    assert payload["status"] == "needs_authorization"
    assert [item["kind"] for item in payload["targets"]] == ["url", "ip"]
