"""Пошук, фільтр і сортування разом після розв'язання конфлікту ЛР2."""

from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_search_filter_and_sort_work_together():
    storage.clear()
    client.post("/items", json={"title": "Принтер не друкує", "status": "new"})
    client.post("/items", json={"title": "Принтер зажував папір", "status": "done"})
    client.post("/items", json={"title": "Принтер без тонера", "status": "new"})
    client.post("/items", json={"title": "Не вмикається проєктор", "status": "new"})

    response = client.get("/items?q=принтер&status=new&sort=-created_at")

    titles = [item["title"] for item in response.json()]
    assert titles == ["Принтер без тонера", "Принтер не друкує"]


def test_unknown_status_is_rejected():
    storage.clear()

    assert client.get("/items?status=lost").status_code == 422
