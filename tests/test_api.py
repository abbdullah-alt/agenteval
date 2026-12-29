"""FastAPI endpoint tests for AgentEval."""

from pathlib import Path

from fastapi.testclient import TestClient

from agenteval.server import create_app


def test_api_lifecycle(tmp_path: Path) -> None:
    app = create_app(db_path=tmp_path / "api_test.db")
    client = TestClient(app)

    health = client.get("/api/health")
    assert health.status_code == 200
    assert health.json()["status"] == "ok"

    runs = client.get("/api/runs")
    assert runs.status_code == 200
    assert len(runs.json()) >= 1

    created = client.post(
        "/api/runs/demo",
        json={"run_name": "CI Test Run", "models": ["gpt-4o-mini", "llama-3.1-8b-local"]},
    )
    assert created.status_code == 200
    run_id = created.json()["id"]

    fetched = client.get(f"/api/runs/{run_id}")
    assert fetched.status_code == 200
    assert len(fetched.json()["summaries"]) == 2

    deleted = client.delete(f"/api/runs/{run_id}")
    assert deleted.status_code == 200
    assert client.get(f"/api/runs/{run_id}").status_code == 404
