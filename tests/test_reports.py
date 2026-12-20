"""Звіти: перевіряємо через ендпойнт, на справжніх записах.

Тести з патча асистента не створювали жодного запису, тому були зелені і тоді,
коли експорт з першим записом падав з 500. Кожен тест тут падає на патчі в
тому вигляді, у якому він прийшов.
"""

import csv
import io

import pytest
from fastapi.testclient import TestClient

from app import reports
from app.main import app
from app.storage import storage

client = TestClient(app)


@pytest.fixture
def export_dir(tmp_path, monkeypatch):
    """Тека експорту в тимчасовому каталозі, щоб тести не смітили в репозиторії."""
    folder = tmp_path / "exports"
    monkeypatch.setattr(reports, "EXPORT_DIR", str(folder))
    storage.clear()
    return folder


def test_summary_counts_statuses():
    storage.clear()
    client.post("/items", json={"title": "Перший"})
    client.post("/items", json={"title": "Другий"})

    assert client.get("/reports/summary").json()["new"] == 2


def test_export_returns_created_item(export_dir):
    client.post("/items", json={"title": "Заявка, з комою"})

    response = client.get("/reports/export.csv")

    assert response.status_code == 200
    rows = list(csv.reader(io.StringIO(response.text)))
    assert rows[0] == ["id", "title", "status", "created_at"]
    assert [row[1] for row in rows[1:]] == ["Заявка, з комою"]
    assert (export_dir / "items.csv").read_bytes().decode("utf-8") == response.text


@pytest.mark.parametrize("name", ["../escaped.csv", "sub/escaped.csv", "..csv", "escaped.txt"])
def test_export_filename_stays_in_export_dir(export_dir, name):
    response = client.get("/reports/export.csv", params={"filename": name})

    assert response.status_code == 400
    assert not (export_dir.parent / "escaped.csv").exists()
    assert not export_dir.exists() or not any(export_dir.iterdir())


def test_export_rejects_absolute_path(export_dir):
    target = export_dir.parent / "absolute.csv"

    response = client.get("/reports/export.csv", params={"filename": str(target)})

    assert response.status_code == 400
    assert not target.exists()
