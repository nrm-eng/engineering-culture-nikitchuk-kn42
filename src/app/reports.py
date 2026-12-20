"""Звіти за записами: зведення за статусами і експорт у CSV."""

import csv
import io
import re
from collections import Counter
from pathlib import Path

from fastapi import APIRouter, HTTPException, Response

from app.models import Item
from app.storage import storage

router = APIRouter(prefix="/reports")

FIELDS = ("id", "title", "status", "created_at")
EXPORT_DIR = "exports"
# Копія експорту лягає тільки в EXPORT_DIR: приймаємо ім'я файла .csv без тек.
# Перший символ не крапка, тому ".." і приховані файли не проходять.
SAFE_NAME = re.compile(r"[A-Za-z0-9_-][A-Za-z0-9._-]*\.csv")


def _as_row(item: Item) -> list[str]:
    return [str(item.id), item.title, item.status.value, item.created_at.isoformat()]


def build_csv(items: list[Item]) -> str:
    """Збирає CSV: рядок заголовків і по рядку на запис."""
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(FIELDS)
    writer.writerows(_as_row(item) for item in items)
    return buffer.getvalue()


@router.get("/summary")
def summary() -> dict[str, int]:
    return dict(Counter(item.status.value for item in storage.list_all()))


@router.get("/export.csv")
def export_csv(filename: str = "items.csv") -> Response:
    """Віддає CSV і лишає копію у теці експорту."""
    if not SAFE_NAME.fullmatch(filename):
        raise HTTPException(status_code=400, detail="filename: лише ім'я файла .csv, без тек")
    content = build_csv(storage.list_all())
    folder = Path(EXPORT_DIR)
    folder.mkdir(parents=True, exist_ok=True)
    (folder / filename).write_text(content, encoding="utf-8", newline="")
    return Response(content=content, media_type="text/csv")
