from fastapi.testclient import TestClient

from jobhunt.main import app


def test_application_workflow(tmp_path, monkeypatch):
    monkeypatch.setenv("JOBHUNT_DB", str(tmp_path / "test.sqlite3"))
    with TestClient(app) as client:
        assert client.get("/").status_code == 200
        body = {"company": "Example", "title": "IT Manager", "skills": ["Azure"]}
        created = client.post("/api/applications", json=body)
        assert created.status_code == 201
        id = created.json()["id"]
        assert client.put(f"/api/applications/{id}", json=body | {"status": "interview"}).status_code == 200
        history = client.get(f"/api/applications/{id}/history").json()
        assert [x["status"] for x in history] == ["lead", "interview"]
        assert client.get("/api/applications", params={"status": "interview"}).json()[0]["id"] == id
        assert client.get("/api/dashboard").json()["counts"]["interview"] == 1
        assert "Example" in client.get("/api/export.csv").text
        assert client.post("/api/interview-questions", json=body).json()["questions"]


def test_matching_and_validation(tmp_path, monkeypatch):
    monkeypatch.setenv("JOBHUNT_DB", str(tmp_path / "test.sqlite3"))
    with TestClient(app) as client:
        result = client.post("/api/match", json={"user_skills": ["Azure"], "job_skills": ["azure", "Python"]}).json()
        assert result == {"matched": ["azure"], "missing": ["python"], "coverage_percent": 50}
        assert client.post("/api/applications", json={"company": "", "title": "Role"}).status_code == 422
        assert client.get("/api/applications/999/history").status_code == 404


def test_ai_prep_requires_configuration(tmp_path, monkeypatch):
    monkeypatch.setenv("JOBHUNT_DB", str(tmp_path / "test.sqlite3"))
    monkeypatch.delenv("LLM_WORKBENCH_URL", raising=False)
    monkeypatch.delenv("LLM_MODEL", raising=False)
    with TestClient(app) as client:
        item = client.post("/api/applications", json={"company": "Example", "title": "Engineer"}).json()
        assert client.post(f"/api/applications/{item['id']}/ai-prep").status_code == 503
