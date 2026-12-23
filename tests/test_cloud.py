from fastapi.testclient import TestClient
import pytest

from jobhunt.main import app


def test_cloud_requires_configuration(tmp_path, monkeypatch):
    monkeypatch.setenv("CLOUD_MODE", "true")
    monkeypatch.delenv("CLOUD_PASSWORD", raising=False)
    monkeypatch.delenv("PUBLIC_ORIGIN", raising=False)
    with pytest.raises(RuntimeError):
        with TestClient(app):
            pass


def test_cloud_auth_and_origin(tmp_path, monkeypatch):
    monkeypatch.setenv("CLOUD_MODE", "true")
    monkeypatch.setenv("CLOUD_PASSWORD", "test-password-123456")
    monkeypatch.setenv("PUBLIC_ORIGIN", "https://example.com")
    monkeypatch.setenv("JOBHUNT_DB", str(tmp_path / "test.sqlite3"))
    with TestClient(app) as client:
        assert client.get("/health").status_code == 200
        assert client.get("/api/applications").status_code == 401
        auth = ("owner", "test-password-123456")
        assert client.get("/api/applications", auth=auth).status_code == 200
        body = {"company": "Example", "title": "Engineer"}
        assert client.post("/api/applications", json=body, auth=auth, headers={"Origin": "https://evil.example"}).status_code == 403
        assert client.post("/api/applications", json=body, auth=auth, headers={"Origin": "https://example.com"}).status_code == 201
