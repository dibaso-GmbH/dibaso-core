from dibaso_common.observability.metrics import metrics_response, record_http_request


def test_metrics_response_contains_prometheus_payload():
    record_http_request(
        service="svc", method="GET", path="/x", status_code=200, duration_seconds=0.01
    )
    resp = metrics_response()
    body = resp.body.decode("utf-8", errors="ignore")
    assert "dibaso_http_requests_total" in body
    assert "dibaso_http_request_duration_seconds" in body
