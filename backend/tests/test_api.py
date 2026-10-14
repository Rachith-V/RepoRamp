from fastapi.testclient import TestClient

def test_health_endpoint(client: TestClient):
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["app"] == "RepoRamp"

def test_preflight_endpoint(client: TestClient):
    response = client.get("/api/preflight")
    assert response.status_code == 200
    data = response.json()
    assert "os" in data
    assert "python" in data

def test_submit_invalid_url(client: TestClient):
    response = client.post("/api/repositories", json={"url": "not-a-url"})
    assert response.status_code == 400

def test_launch_requires_approval(client: TestClient):
    response = client.post(
        "/api/repositories/non-existent-id/launch",
        json={"repository_id": "non-existent-id", "approved": False}
    )
    assert response.status_code == 400
    assert "Explicit user approval is required" in response.json()["detail"]
