from dibaso_common.observability.redaction import redact_mapping


def test_redacts_sensitive_fields():
    payload = {
        "authorization": "Bearer secret-token",
        "iban": "DE89370400440532013000",
        "safe": "ok",
    }
    redacted = redact_mapping(payload, mode="mask", preview_chars=4)
    assert redacted["safe"] == "ok"
    assert redacted["authorization"] != payload["authorization"]
    assert "secret" not in redacted["authorization"]
    assert redacted["iban"] != payload["iban"]
