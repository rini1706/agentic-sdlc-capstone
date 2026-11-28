import pytest
from fastapi.testclient import TestClient

from src.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("TASKS_DB_PATH", str(tmp_path / "test_tasks.db"))
    with TestClient(app) as c:  # entering the context runs lifespan -> init_db()
        yield c


def test_create_task_title_only(client):
    response = client.post("/tasks", json={"title": "Buy milk"})
    assert response.status_code == 201
    body = response.json()
    assert body["id"] == 1
    assert body["title"] == "Buy milk"
    assert body["description"] is None
    assert body["status"] == "todo"


def test_create_task_all_fields(client):
    payload = {"title": "Write report", "description": "Q4 summary", "status": "in_progress"}
    response = client.post("/tasks", json=payload)
    assert response.status_code == 201
    body = response.json()
    assert body["title"] == "Write report"
    assert body["description"] == "Q4 summary"
    assert body["status"] == "in_progress"


def test_sequential_ids(client):
    first = client.post("/tasks", json={"title": "One"}).json()
    second = client.post("/tasks", json={"title": "Two"}).json()
    assert second["id"] == first["id"] + 1


def test_list_tasks(client):
    client.post("/tasks", json={"title": "One"})
    client.post("/tasks", json={"title": "Two"})
    response = client.get("/tasks")
    assert response.status_code == 200
    assert [t["title"] for t in response.json()] == ["One", "Two"]


def test_get_task_by_id(client):
    created = client.post("/tasks", json={"title": "One"}).json()
    response = client.get(f"/tasks/{created['id']}")
    assert response.status_code == 200
    assert response.json() == created


def test_patch_single_field(client):
    created = client.post(
        "/tasks", json={"title": "One", "description": "desc"}
    ).json()
    response = client.patch(f"/tasks/{created['id']}", json={"status": "done"})
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "done"
    assert body["title"] == "One"
    assert body["description"] == "desc"


def test_patch_multiple_fields(client):
    created = client.post(
        "/tasks", json={"title": "One", "description": "desc"}
    ).json()
    response = client.patch(
        f"/tasks/{created['id']}", json={"title": "Uno", "status": "in_progress"}
    )
    assert response.status_code == 200
    body = response.json()
    assert body["title"] == "Uno"
    assert body["status"] == "in_progress"
    assert body["description"] == "desc"


def test_delete_task_then_get_404(client):
    created = client.post("/tasks", json={"title": "One"}).json()
    response = client.delete(f"/tasks/{created['id']}")
    assert response.status_code == 200
    assert response.json() == {"message": "Task deleted"}
    assert client.get(f"/tasks/{created['id']}").status_code == 404


def test_post_invalid_status_returns_422(client):
    response = client.post("/tasks", json={"title": "One", "status": "bogus"})
    assert response.status_code == 422


def test_patch_invalid_status_returns_422(client):
    created = client.post("/tasks", json={"title": "One"}).json()
    response = client.patch(f"/tasks/{created['id']}", json={"status": "bogus"})
    assert response.status_code == 422


def test_patch_title_null_returns_422(client):
    created = client.post("/tasks", json={"title": "One"}).json()
    response = client.patch(f"/tasks/{created['id']}", json={"title": None})
    assert response.status_code == 422


def test_patch_status_null_returns_422(client):
    created = client.post("/tasks", json={"title": "One"}).json()
    response = client.patch(f"/tasks/{created['id']}", json={"status": None})
    assert response.status_code == 422


def test_patch_description_null_clears_description(client):
    created = client.post(
        "/tasks", json={"title": "One", "description": "desc"}
    ).json()
    response = client.patch(f"/tasks/{created['id']}", json={"description": None})
    assert response.status_code == 200
    body = response.json()
    assert body["description"] is None
    assert body["title"] == "One"
    assert body["status"] == "todo"


def test_unknown_id_returns_404(client):
    expected = {"detail": "Task with ID 999 does not exist"}
    for response in (
        client.get("/tasks/999"),
        client.patch("/tasks/999", json={"title": "x"}),
        client.delete("/tasks/999"),
    ):
        assert response.status_code == 404
        assert response.json() == expected
