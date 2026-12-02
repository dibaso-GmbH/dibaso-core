from pathlib import Path


def test_backend_ts_forwards_request_headers():
    text = Path("apps/ui_shell/src/lib/server/backend.ts").read_text(encoding="utf-8")
    assert "x-request-id" in text
    assert "traceparent" in text
