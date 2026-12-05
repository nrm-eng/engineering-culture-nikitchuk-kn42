"""Видалення помилкової заявки, issue #5."""

from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_deleted_request_disappears():
    storage.clear()
    item_id = client.post("/items", json={"title": "Подав двічі"}).json()["id"]

    response = client.delete(f"/items/{item_id}")

    assert response.status_code == 204
    assert client.get("/items").json() == []
    assert client.get(f"/items/{item_id}").status_code == 404


def test_second_delete_of_same_request_gives_404():
    storage.clear()
    item_id = client.post("/items", json={"title": "Подав двічі"}).json()["id"]
    client.delete(f"/items/{item_id}")

    assert client.delete(f"/items/{item_id}").status_code == 404


def test_delete_of_unknown_request_gives_404():
    storage.clear()

    assert client.delete("/items/999").status_code == 404
