from pathlib import Path


def test_services_expose_metrics_or_health_in_source():
    checks = [
        'apps/core_api/src/core_api/main.py',
        'apps/agent_api/src/agent_api/main.py',
        'apps/enterprise_core_gateway/src/enterprise_core_gateway/main.py',
        'apps/edge_gateway/src/edge_gateway/main.py',
        'apps/job_worker/src/job_worker/main.py',
        'apps/mcp_server/src/mcp_server/main.py',
    ]
    for path in checks:
        text = Path(path).read_text(encoding='utf-8')
        assert '/metrics' in text or "metrics_response()" in text
        assert '/health' in text or 'status' in text
