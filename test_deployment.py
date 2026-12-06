import os
os.environ["MEMORY_MODE"] = "baseline"
from fastapi.testclient import TestClient
import app

def test_health_and_cors():
    client=TestClient(app.app)
    assert client.get("/health").json()["ok"] is True
    r=client.options("/api/memory", headers={
        "Origin":"http://localhost:3000",
        "Access-Control-Request-Method":"POST",
        "Access-Control-Request-Headers":"x-memorymesh-token"})
    assert r.status_code == 200
    assert r.headers["access-control-allow-origin"] == "http://localhost:3000"

def test_write_token(monkeypatch):
    client=TestClient(app.app)
    monkeypatch.setenv("MEMORYMESH_WRITE_TOKEN", "test-only-token")
    assert client.post("/api/reset", json={}).status_code == 401
    assert client.post("/api/reset", json={}, headers={
        "X-MemoryMesh-Token": "test-only-token"}).status_code == 200
