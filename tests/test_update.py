"""Оновлення запису: PATCH /items/{id}."""

from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def create(title: str = "Не працює проєктор", description: str = "Аудиторія 214") -> dict:
    storage.clear()
    return client.post("/items", json={"title": title, "description": description}).json()


def test_partial_update_changes_only_given_fields():
    item = create()

    response = client.patch(f"/items/{item['id']}", json={"status": "in_progress"})

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "in_progress"
    assert body["title"] == item["title"]
    assert body["description"] == item["description"]
    assert body["created_at"] == item["created_at"]
    assert client.get(f"/items/{item['id']}").json() == body


def test_update_unknown_id_gives_404():
    create()

    assert client.patch("/items/999", json={"status": "done"}).status_code == 404


def test_update_rejects_empty_title():
    item = create()

    assert client.patch(f"/items/{item['id']}", json={"title": ""}).status_code == 422


def test_update_rejects_explicit_null():
    item = create()

    response = client.patch(f"/items/{item['id']}", json={"title": None})

    assert response.status_code == 422
    assert client.get(f"/items/{item['id']}").json()["title"] == item["title"]
