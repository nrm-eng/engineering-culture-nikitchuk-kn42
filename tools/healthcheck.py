#!/usr/bin/env python3
"""Перевірка доступності: стукає в /health і виходить з кодом 0 або 1.

    python3 tools/healthcheck.py http://127.0.0.1:8000
    echo $?

0 означає, що /health відповів 200. 1 означає будь-що інше: інший код,
відмова з'єднання або тиша довше за таймаут. Тільки стандартна бібліотека.
"""

import sys
import urllib.error
import urllib.request

TIMEOUT = 3.0


def check(base_url: str) -> int:
    url = base_url.rstrip("/") + "/health"
    try:
        with urllib.request.urlopen(url, timeout=TIMEOUT) as response:
            status = response.status
    except urllib.error.HTTPError as error:
        status = error.code
    except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as error:
        print(f"FAIL {url}: {error}", file=sys.stderr)
        return 1
    if status == 200:
        print(f"OK {url}")
        return 0
    print(f"FAIL {url}: код {status}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000"
    sys.exit(check(target))
