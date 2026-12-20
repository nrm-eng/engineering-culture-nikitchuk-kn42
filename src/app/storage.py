"""Сховище записів.

Дані живуть у пам'яті процесу і зникають після перезапуску. Для стартового
сервісу цього достатньо. Якщо ви візьмете з беклогу фічу, якій потрібне
справжнє сховище, замініть цей клас, а не розтягуйте роботу з даними по
всьому коду.
"""

from datetime import UTC, datetime

from app.models import Item, ItemCreate

# Заявки живуть у пам'яті процесу, тому їх кількість обмежена: без межі
# потік запитів забрав би всю пам'ять, і сервіс упав би разом з усіма заявками.
MAX_ITEMS = 1000


class StorageFullError(Exception):
    """Сховище заповнене, нову заявку прийняти не можна."""


class ItemStorage:
    def __init__(self, max_items: int = MAX_ITEMS) -> None:
        self._items: dict[int, Item] = {}
        self._next_id = 1
        self.max_items = max_items

    def add(self, payload: ItemCreate) -> Item:
        if len(self._items) >= self.max_items:
            raise StorageFullError
        item = Item(
            id=self._next_id,
            created_at=datetime.now(UTC),
            **payload.model_dump(),
        )
        self._items[item.id] = item
        self._next_id += 1
        return item

    def list_all(self) -> list[Item]:
        return list(self._items.values())

    def get(self, item_id: int) -> Item | None:
        return self._items.get(item_id)

    def update(self, item_id: int, changes: dict[str, object]) -> Item | None:
        """Підставляє передані поля в наявний запис. Немає запису, повертає None."""
        item = self._items.get(item_id)
        if item is None:
            return None
        updated = item.model_copy(update=changes)
        self._items[item_id] = updated
        return updated

    def delete(self, item_id: int) -> bool:
        return self._items.pop(item_id, None) is not None

    def clear(self) -> None:
        self._items.clear()
        self._next_id = 1


storage = ItemStorage()
