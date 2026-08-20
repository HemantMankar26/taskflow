import os
os.environ["DATABASE_URL"] = "sqlite:///./test.db"

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def _get_token():
    resp = client.post("/token", params={"username": "demo"})
    return resp.json()["access_token"]


def test_create_task_requires_auth():
    resp = client.post("/tasks", json={"name": "demo-task"})
    assert resp.status_code == 401


def test_list_tasks_with_auth():
    token = _get_token()
    headers = {"Authorization": f"Bearer {token}"}
    resp = client.get("/tasks", headers=headers)
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)
