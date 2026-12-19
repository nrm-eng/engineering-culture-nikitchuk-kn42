"""Вікно звернень після оновлення.

Інцидент 2026-12-19: через 90 секунд після старту кожен третій виклик ділив на
порожній список. Тести підміняють годинник, щоб дійти до цього стану за мить.
"""

from app import archive


def fake_clock(monkeypatch):
    now = [1000.0]
    monkeypatch.setattr(archive.time, "monotonic", lambda: now[0])
    return now


def test_average_on_every_third_call(monkeypatch):
    fake_clock(monkeypatch)
    window = archive.RecentWindow()
    assert window.observe(2) is None
    assert window.observe(4) is None
    assert window.observe(100) == 3.0


def test_no_crash_after_window_rotates(monkeypatch):
    now = fake_clock(monkeypatch)
    window = archive.RecentWindow()
    now[0] += archive.WINDOW_SECONDS
    results = [window.observe(5) for _ in range(9)]
    assert results[2::3] == [5.0, 5.0, 5.0]


def test_rotation_drops_old_values_once(monkeypatch):
    now = fake_clock(monkeypatch)
    window = archive.RecentWindow()
    assert [window.observe(10), window.observe(10)] == [None, None]
    now[0] += archive.WINDOW_SECONDS
    assert window.observe(10) is None
    assert [window.observe(1), window.observe(1), window.observe(1)] == [None, None, 1.0]
