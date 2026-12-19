import json
import logging

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.main import app
from app.observability import JsonFormatter, install

client = TestClient(app)


class Lines(logging.Handler):
    def __init__(self) -> None:
        super().__init__()
        self.setFormatter(JsonFormatter())
        self.rows: list[dict] = []

    def emit(self, record: logging.LogRecord) -> None:
        self.rows.append(json.loads(self.format(record)))


def capture() -> Lines:
    handler = Lines()
    logging.getLogger("app").addHandler(handler)
    return handler


def test_each_request_gets_its_own_request_id():
    first = client.get("/health").headers["X-Request-ID"]
    second = client.get("/health").headers["X-Request-ID"]

    assert first != second


def test_request_line_has_all_fields_and_level_by_status():
    lines = capture()
    try:
        client.get("/items/987654")
    finally:
        logging.getLogger("app").removeHandler(lines)

    row = [r for r in lines.rows if r["event"] == "request"][-1]
    assert set(row) >= {
        "ts",
        "level",
        "event",
        "request_id",
        "method",
        "path",
        "status",
        "duration_ms",
    }
    assert row["status"] == 404
    assert row["level"] == "warning"
    assert row["ts"].endswith("+00:00")


def test_metrics_count_requests_and_only_5xx_as_errors():
    before = client.get("/metrics").json()
    client.get("/items/987654")

    after = client.get("/metrics").json()

    assert after["requests_total"] == before["requests_total"] + 2
    assert after["errors_total"] == before["errors_total"]
    assert after["status_codes"]["404"] >= 1
    assert after["duration_ms_p95"] >= 0


def test_crash_in_endpoint_is_logged_and_counted():
    broken = FastAPI()
    metrics = install(broken)

    @broken.get("/boom")
    def boom():
        raise RuntimeError("зламалось")

    lines = capture()
    try:
        response = TestClient(broken, raise_server_exceptions=False).get("/boom")
    finally:
        logging.getLogger("app").removeHandler(lines)

    assert response.status_code == 500
    assert metrics.errors_total == 1
    row = lines.rows[-1]
    assert row["level"] == "error"
    assert row["status"] == 500
    assert row["error"] == "RuntimeError"
