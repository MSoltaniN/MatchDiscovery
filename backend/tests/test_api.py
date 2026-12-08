from fastapi.testclient import TestClient
from backend.app.main import app

def test_health():
    with TestClient(app) as client:
        assert client.get("/api/health").json() == {"status": "ok"}

def test_settings_never_return_key():
    with TestClient(app) as client:
        assert set(client.get("/api/model/settings").json()) == {"base_url", "model", "configured"}
