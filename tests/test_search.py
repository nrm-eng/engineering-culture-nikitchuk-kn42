"""Пошук заявок за словом з назви, issue #2."""

from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def add_requests() -> None:
    storage.clear()
    client.post("/items", json={"title": "Не вмикається проєктор"})
    client.post("/items", json={"title": "Принтер друкує порожні аркуші"})


def titles(url: str) -> list[str]:
    return [item["title"] for item in client.get(url).json()]


def test_search_finds_request_by_word_in_title():
    add_requests()

    assert titles("/items?q=принтер") == ["Принтер друкує порожні аркуші"]


def test_search_ignores_letter_case():
    add_requests()

    assert titles("/items?q=ПРОЄКТОР") == ["Не вмикається проєктор"]


def test_empty_search_returns_all_requests():
    add_requests()

    assert len(titles("/items?q=")) == 2


def test_search_without_match_returns_empty_list():
    add_requests()

    assert titles("/items?q=клавіатура") == []
