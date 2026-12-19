"""Структуровані логи і лічильники запитів.

Кожен запит дає один рядок JSON у stdout з полями ts, level, event,
request_id, method, path, status і duration_ms. Ті самі запити рахуються в
пам'яті процесу і віддаються на GET /metrics. Після перезапуску лічильники
починаються з нуля.
"""

import json
import logging
import sys
import time
import uuid
from collections import Counter
from datetime import UTC, datetime
from threading import Lock

from fastapi import FastAPI, Request

logger = logging.getLogger("app")


class JsonFormatter(logging.Formatter):
    """Один запис це один рядок JSON, час у UTC з часовим поясом."""

    def format(self, record: logging.LogRecord) -> str:
        entry = {
            "ts": datetime.fromtimestamp(record.created, UTC).isoformat(),
            "level": record.levelname.lower(),
            "event": record.getMessage(),
        }
        entry.update(getattr(record, "fields", {}))
        return json.dumps(entry, ensure_ascii=False)


def setup_logging() -> None:
    if logger.handlers:
        return
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter())
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    logger.propagate = False


def log_event(event: str, level: int = logging.INFO, **fields: object) -> None:
    logger.log(level, event, extra={"fields": fields})


def level_for(status: int) -> int:
    """info до 400, warning від 400 до 500, error від 500."""
    if status >= 500:
        return logging.ERROR
    if status >= 400:
        return logging.WARNING
    return logging.INFO


class Metrics:
    """Лічильники запитів у пам'яті процесу."""

    def __init__(self) -> None:
        self._lock = Lock()
        self.requests_total = 0
        self.errors_total = 0
        self.status_codes: Counter[str] = Counter()
        self.durations: list[float] = []

    def record(self, status: int, duration_ms: float) -> None:
        with self._lock:
            self.requests_total += 1
            if status >= 500:
                self.errors_total += 1
            self.status_codes[str(status)] += 1
            self.durations.append(duration_ms)

    def p95(self) -> float:
        """Значення, нижче за яке лягли 95% запитів, методом найближчого рангу."""
        if not self.durations:
            return 0.0
        ordered = sorted(self.durations)
        rank = max(1, -(-95 * len(ordered) // 100))
        return round(ordered[rank - 1], 2)

    def snapshot(self) -> dict[str, object]:
        with self._lock:
            return {
                "requests_total": self.requests_total,
                "errors_total": self.errors_total,
                "status_codes": dict(sorted(self.status_codes.items())),
                "duration_ms_p95": self.p95(),
            }


def install(app: FastAPI) -> Metrics:
    """Вішає на застосунок middleware логів і ендпойнт /metrics."""
    metrics = Metrics()
    app.state.metrics = metrics

    @app.middleware("http")
    async def log_requests(request: Request, call_next):
        request_id = uuid.uuid4().hex[:8]
        start = time.perf_counter()
        fields = {"request_id": request_id, "method": request.method, "path": request.url.path}
        try:
            response = await call_next(request)
        except Exception as error:
            # Без цього блоку падіння ендпойнта пролітає повз лог і лічильники:
            # клієнт бачить 500, а errors_total лишається нулем.
            duration_ms = round((time.perf_counter() - start) * 1000, 2)
            metrics.record(500, duration_ms)
            log_event(
                "request",
                logging.ERROR,
                **fields,
                status=500,
                duration_ms=duration_ms,
                error=type(error).__name__,
            )
            raise
        duration_ms = round((time.perf_counter() - start) * 1000, 2)
        metrics.record(response.status_code, duration_ms)
        log_event(
            "request",
            level_for(response.status_code),
            **fields,
            status=response.status_code,
            duration_ms=duration_ms,
        )
        response.headers["X-Request-ID"] = request_id
        return response

    @app.get("/metrics")
    def get_metrics() -> dict[str, object]:
        """Лічильники з моменту старту процесу."""
        return metrics.snapshot()

    return metrics
