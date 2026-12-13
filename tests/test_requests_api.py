"""Інтеграційні тести: запит у сервіс і відповідь з нього."""

from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_missing_request_gives_404():
    storage.clear()

    response = client.get("/items/999")

    assert response.status_code == 404


def test_request_with_empty_title_is_rejected():
    storage.clear()

    response = client.post("/items", json={"title": ""})

    assert response.status_code == 422
    assert client.get("/items").json() == []


def test_new_request_starts_with_status_new():
    storage.clear()

    response = client.post("/items", json={"title": "Принтер друкує порожні аркуші"})

    assert response.status_code == 201
    assert response.json()["status"] == "new"
