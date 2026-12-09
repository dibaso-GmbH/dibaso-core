"""Unit tests for the contract graph extractors and route rules (plan 181 P1/P2) on small fixtures."""

import pytest

from scripts.contract_graph import extract_py_routes, extract_ui_calls, rules_routes
from scripts.contract_graph.__main__ import build
from scripts.contract_graph.model import Node

TOPOLOGY = """
services:
  api: {app: "apps/api/src/api/main.py:app"}
  web: {}
router_factories:
  build_ui: "libs/lib/src/lib/factory.py:router"
ui:
  service: web
  routes: web/routes
  sources: [web, pkgs/*/src]
  exempt: [web/client.ts]
  proxies: {/api/backend: api}
  clients:
    apiGet: {arg: 0, base: /api/backend, method: GET}
    apiPost: {arg: 0, base: /api/backend, method: POST}
    backendJson: {arg: 1, service: api, method: GET}
    fetch: {arg: 0, method: GET}
    goto: {arg: 0}
"""

FILES = {
    "apps/api/src/api/main.py": """
from fastapi import FastAPI
from lib.items import router as items_router
from lib.factory import build_ui
from .local import router
app = FastAPI()
app.include_router(items_router)
app.include_router(build_ui())
app.include_router(router)
@app.get("/health")
async def health(): ...
""",
    "apps/api/src/api/local.py": """
from fastapi import APIRouter
router = APIRouter()
inner = APIRouter(prefix="/v1/inner")
@inner.delete("/{key}")
async def drop(key): ...
router.include_router(inner)
""",
    "libs/lib/src/lib/items.py": """
from fastapi import APIRouter
router = APIRouter(prefix="/v1/items")
@router.get("/{item_id}")
async def get_item(item_id): ...
@router.put("/{item_id}")
async def put_item(item_id): ...
""",
    "libs/lib/src/lib/factory.py": """
from fastapi import APIRouter
def build_ui():
    router = APIRouter(prefix="/v1/ui")
    @router.post("/data/{entity}/list")
    async def rows(entity): ...
    return router
""",
    "web/routes/(app)/items/[id]/+page.svelte": "",
    "web/routes/api/session/+server.ts": "export const GET = () => new Response();\n",
    "web/client.ts": "export const apiGet = (path) => fetch(`${base}${path}`);\n",
    "web/Item.svelte": """<script>
  apiGet(`/v1/items/${id}?full=1`);
  apiPost(`/v1/items/${id}`, { a: 'x, y' }, 'PUT');
  apiPost('/v1/items/1', {});
  // contract: base=/api/backend
  fetch(`${API_BASE}/v1/inner/${k}`, { method: 'DELETE' });
  fetch('/api/session');
  backendJson(event, '/v1/ui/data/x/list', { method: 'POST' });
  goto(target);
</script>
<a href="/items/{item.id}">x</a> <a href="/nowhere">y</a> <a href="https://example.org">z</a>
""",
    "pkgs/p/src/x.test.ts": "apiGet('/v1/never');\n",
}


@pytest.fixture
def repo(tmp_path):
    (tmp_path / "contracts").mkdir()
    (tmp_path / "contracts/topology.yaml").write_text(TOPOLOGY)
    for rel, text in FILES.items():
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / rel).write_text(text)
    return tmp_path


def test_py_routes_follow_imports_factories_and_nested_routers(repo):
    nodes, _, _ = build(repo)
    assert {n.id for n in nodes if n.kind == "route"} == {
        "api GET /health",
        "api GET /v1/items/{item_id}",
        "api PUT /v1/items/{item_id}",
        "api POST /v1/ui/data/{entity}/list",
        "api DELETE /v1/inner/{key}",
        "web GET /api/session",
    }


def test_unresolvable_include_router_fails(repo):
    (repo / "apps/api/src/api/main.py").write_text(
        "from fastapi import FastAPI\napp = FastAPI()\napp.include_router(make())\n"
    )
    with pytest.raises(ValueError, match="cannot resolve include_router"):
        extract_py_routes.extract(
            repo,
            {"services": {"api": {"app": "apps/api/src/api/main.py:app"}}, "router_factories": {}},
        )


@pytest.mark.parametrize(
    ("arg", "literal"),
    [
        ("'/v1/x'", "/v1/x"),
        ('"/v1/x"', "/v1/x"),
        ("`/v1/${a}/b/${f(`${c}`)}`", "/v1/{}/b/{}"),
        ("'/v1/' + x", None),
        ("path", None),
    ],
)
def test_literal(arg, literal):
    assert extract_ui_calls._literal(arg) == literal


def test_ui_calls_links_and_pages(repo):
    nodes, _, _ = build(repo)
    ui = {(n.kind, n.method, n.path, n.service) for n in nodes if n.kind.startswith("ui_")}
    assert ui == {
        ("ui_call", "GET", "/api/backend/v1/items/{}", ""),
        ("ui_call", "PUT", "/api/backend/v1/items/{}", ""),
        ("ui_call", "POST", "/api/backend/v1/items/1", ""),
        ("ui_call", "DELETE", "/api/backend/v1/inner/{}", ""),
        ("ui_call", "GET", "/api/session", ""),
        ("ui_call", "POST", "/v1/ui/data/x/list", "api"),
        ("ui_link", "", "target", ""),
        ("ui_link", "", "/items/{}", ""),
        ("ui_link", "", "/nowhere", ""),
        ("ui_page", "", "/items/{id}", ""),
    }


@pytest.mark.parametrize(
    ("template", "path", "ok"),
    [
        ("/v1/items/{item_id}", "/v1/items/{}", True),
        ("/v1/items/{item_id}", "/v1/items/1", True),
        ("/e/{entity}/list", "/e/{}/list{}", True),
        ("/e/{entity}/list", "/e/{}/new", False),
        ("/e/{entity}/{id}", "/e/{}", False),
    ],
)
def test_matches(template, path, ok):
    assert rules_routes.matches(template, path) is ok


def test_route_rules(repo):
    nodes, edges, violations = build(repo)
    assert {(v.rule, v.detail) for v in violations} == {
        ("CG-ROUTE-001", "POST /api/backend/v1/items/1 -> api"),
        ("CG-ROUTE-002", "/nowhere"),
        ("CG-ROUTE-003", "target"),
    }
    assert ("web/Item.svelte:7 GET /api/session", "web GET /api/session") in {
        (e.src, e.dst) for e in edges if e.kind == "TARGETS"
    }


def test_annotation_only_replaces_a_non_literal_base():
    node = extract_ui_calls._node(
        "a.ts", 1, "x", "{}/v1", "// contract: base=/api/backend", {"method": "GET"}
    )
    assert node == Node(
        "ui_call", "a.ts:1 GET /api/backend/v1", "a.ts", 1, "", "GET", "/api/backend/v1"
    )
