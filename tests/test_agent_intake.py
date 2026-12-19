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
