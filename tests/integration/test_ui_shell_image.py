"""The ui-shell image (plan 209 A5): its Caddy proxy and its static files, against a stub upstream."""

import re
import time
from pathlib import Path

import httpx
import pytest
from testcontainers.core.container import DockerContainer
from testcontainers.core.image import DockerImage
from testcontainers.core.network import Network
from testcontainers.core.wait_strategies import HttpWaitStrategy, LogMessageWaitStrategy

pytestmark = pytest.mark.integration

ROOT = Path(__file__).resolve().parents[2]
STUB = """
import json, sys, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

class Echo(BaseHTTPRequestHandler):
    def answer(self):
        body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        if self.path == "/redirect":
            self.send_response(302)
            self.send_header("Location", "http://upstream:8010/elsewhere")
            self.end_headers()
        elif self.path == "/empty":
            self.send_response(204)
            self.end_headers()
        elif self.path == "/stream":
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.end_headers()
            for i in range(3):
                self.wfile.write(f"data: {i}\\n\\n".encode())
                self.wfile.flush()
                time.sleep(0.5)
        else:
            out = json.dumps({"path": self.path, "headers": {k.lower(): v for k, v in self.headers.items()}, "size": len(body)}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Content-Length", str(len(out)))
            self.end_headers()
            self.wfile.write(out)
    do_GET = do_POST = do_PUT = do_PATCH = do_DELETE = answer
    def log_message(self, *args):
        pass

for port in (8010, 8020):
    threading.Thread(target=ThreadingHTTPServer(("0.0.0.0", port), Echo).serve_forever).start()
print("ready", flush=True)
"""


@pytest.fixture(scope="module")
def ui():
    with (
        Network() as network,
        DockerImage(
            path=ROOT, dockerfile_path="apps/ui_shell/Dockerfile", tag="dibaso/ui-shell:test"
        ) as image,
        DockerContainer("python:3.14-slim")
        .with_network(network)
        .with_network_aliases("upstream")
        .with_command(["python", "-I", "-c", STUB])
        .waiting_for(LogMessageWaitStrategy("ready")),
        DockerContainer(str(image))
        .with_network(network)
        .with_env("DIBASO_API_BASE_URL", "http://upstream:8010")
        .with_env("DIBASO_AGENT_API_BASE_URL", "http://upstream:8020")
        .with_exposed_ports(4173)
        .waiting_for(HttpWaitStrategy(4173, "/")) as container,
        httpx.Client(
            base_url=f"http://{container.get_container_host_ip()}:{container.get_exposed_port(4173)}"
        ) as client,
    ):
        yield client


@pytest.mark.parametrize(
    ("path", "upstream", "forwarded"),
    [
        ("/api/backend/v1/x?q=1&r=2", "upstream:8010", "/v1/x?q=1&r=2"),
        ("/api/backend/agent/v1/y", "upstream:8020", "/v1/y"),
    ],
)
def test_an_api_path_reaches_its_upstream_without_prefix_cookie_language_or_cors(
    ui, path, upstream, forwarded
):
    sent = {
        "Cookie": "a=b",
        "Accept-Language": "de",
        "Authorization": "Bearer t",
        "X-Dibaso-Tenant-Id": "7",
    }
    response = ui.get(path, headers=sent)
    echo = response.json()
    assert (echo["path"], echo["headers"]["host"]) == (forwarded, upstream)
    assert (echo["headers"]["authorization"], echo["headers"]["x-dibaso-tenant-id"]) == (
        "Bearer t",
        "7",
    )
    assert "cookie" not in echo["headers"] and "accept-language" not in echo["headers"]
    assert not [h for h in response.headers if h.lower().startswith("access-control-")]


@pytest.mark.parametrize(
    ("prefix", "allowed"),
    [
        ("/api/backend", {"GET", "POST", "PUT", "PATCH", "DELETE"}),
        ("/api/backend/agent", {"GET", "POST"}),
    ],
)
def test_each_target_allows_only_its_methods(ui, prefix, allowed):
    for method in ("GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"):
        status = ui.request(method, f"{prefix}/v1/x").status_code
        assert status == (200 if method in allowed else 405), method


def test_status_redirect_and_stream_pass_through(ui):
    assert ui.get("/api/backend/empty").status_code == 204
    redirect = ui.get("/api/backend/redirect")
    assert (redirect.status_code, redirect.headers["location"]) == (
        302,
        "http://upstream:8010/elsewhere",
    )
    with ui.stream("GET", "/api/backend/stream") as response:
        arrived = [time.monotonic() for line in response.iter_lines() if line]
    assert len(arrived) == 3 and arrived[-1] - arrived[0] > 0.5


def test_an_escaped_slash_in_an_api_path_is_refused_and_one_in_the_query_is_not(ui):
    for path in ("/api/backend/v1/x%2F..%2Fy/list", "/api/backend/agent/v1/x%5c..%5Cy"):
        assert ui.post(path).status_code == 400, path
    assert ui.get("/api/backend/v1/x%20y?q=a%2Fb").json()["path"] == "/v1/x%20y?q=a%2Fb"


def test_a_large_body_and_a_foreign_origin_are_refused(ui):
    assert ui.post("/api/backend/v1/x", content=b"x" * 524_289).status_code == 413
    assert ui.post("/api/backend/v1/x", content=b"x" * 524_288).json()["size"] == 524_288
    own = str(ui.base_url).rstrip("/")
    assert (
        ui.post("/api/backend/v1/x", headers={"Origin": "http://evil.example"}).status_code == 403
    )
    assert ui.post("/api/backend/v1/x", headers={"Origin": own}).status_code == 200
    assert ui.get("/api/backend/v1/x", headers={"Origin": "http://evil.example"}).status_code == 200
    behind_tls = {"Host": "app.example", "Origin": "https://app.example"}
    assert ui.post("/api/backend/v1/x", headers=behind_tls).status_code == 200


def test_pages_get_the_fallback_and_assets_do_not(ui):
    for path in ("/", "/customers/42"):
        page = ui.get(path)
        assert (page.status_code, page.headers["cache-control"]) == (200, "no-cache")
        assert page.headers["content-type"].startswith("text/html")
    for path in ("/_app/missing.js", "/_app/missing", "/api/other", "/missing.png"):
        assert ui.get(path).status_code == 404, path
    assert "immutable" not in ui.get("/_app/immutable/missing.js").headers.get("cache-control", "")
    assets = re.findall(r'/_app/immutable/[^"]+\.js', ui.get("/").text)
    asset = max(assets, key=lambda path: len(ui.get(path).content))
    response = ui.get(asset, headers={"Accept-Encoding": "gzip"})
    assert response.headers["cache-control"] == "public, max-age=31536000, immutable"
    assert response.headers["content-encoding"] == "gzip"
    assert ui.get("/service-worker.js").headers["cache-control"] == "no-cache"
