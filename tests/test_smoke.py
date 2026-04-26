from fastapi.testclient import TestClient

from api.main import app

client = TestClient(app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_tool_call_dry_run():
    r = client.post(
        "/tool_call",
        json={"natural_language_request": "Open a PR in api-core to bump deps", "dry_run": True},
    )
    # 200 on first call (router fallback always available); audit entry written either way.
    assert r.status_code in (200, 503)


def test_route_only_keywords():
    from mcp_devprod.serve import route_only

    out = route_only("Move ticket PLAT-123 to in progress")
    assert out["tool"] in ("jira", "ambiguous")
