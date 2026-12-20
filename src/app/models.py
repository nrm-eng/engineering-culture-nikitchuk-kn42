"""Моделі даних сервісу."""

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field, model_validator


class ItemStatus(str, Enum):
    new = "new"
    in_progress = "in_progress"
    done = "done"


class ItemCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str = Field(default="", max_length=2000)
    status: ItemStatus = ItemStatus.new


class ItemUpdate(BaseModel):
    """Часткове оновлення: передані поля міняються, решта лишається як була."""

    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=2000)
    status: ItemStatus | None = None

    @model_validator(mode="after")
    def reject_explicit_null(self) -> "ItemUpdate":
        # Пропущене поле лишає значення як було. Явний null стер би його, тому це 422.
        for name in self.model_fields_set:
            if getattr(self, name) is None:
                raise ValueError(f"{name}: null не можна, пропустіть поле, щоб лишити як було")
        return self


class Item(ItemCreate):
    id: int
    created_at: datetime
