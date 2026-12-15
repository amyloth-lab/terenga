from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_root():
    res = client.get("/")
    assert res.status_code == 200
    data = res.json()
    assert data["service"] == "terenga"
    assert "git_sha" in data

def test_healthz():
    res = client.get("/healthz")
    assert res.status_code == 200
    assert res.json() == {"status": "alive"}

def test_readyz():
    res = client.get("/readyz")
    assert res.status_code == 200
    assert res.json() == {"status": "ready"}

def test_metrics():
    response = client.get("/metrics")
    assert response.status_code == 200
    assert "http_requests_total" in response.text
