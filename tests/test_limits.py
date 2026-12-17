from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_too_long_description_is_rejected():
    storage.clear()

    response = client.post("/items", json={"title": "Принтер", "description": "x" * 2001})

    assert response.status_code == 422
    assert storage.list_all() == []


def test_description_at_limit_is_accepted():
    storage.clear()

    response = client.post("/items", json={"title": "Принтер", "description": "x" * 2000})

    assert response.status_code == 201


def test_full_storage_rejects_new_item(monkeypatch):
    storage.clear()
    monkeypatch.setattr(storage, "max_items", 2)
    client.post("/items", json={"title": "Перша"})
    client.post("/items", json={"title": "Друга"})

    response = client.post("/items", json={"title": "Третя"})

    assert response.status_code == 507
    assert len(storage.list_all()) == 2
