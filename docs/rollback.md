# Відкат 0.1.1 на 0.1.0

Репетиція відбулась 2026-12-13 у Codespace. Час нижче за годинником Codespace, це UTC.

## Що сталось

О 11:12:43 я запустив 0.1.1 тією самою командою, якою запускав 0.1.0, змінив лише тег:

```bash
docker run --rm -p 8000:8000 ghcr.io/nrm-eng/engineering-culture-nikitchuk-kn42:v0.1.1
```

Образ стягнувся, контейнер завершився за кілька секунд. Лог після pull, дослівно:

```
Стартує Starter Service, оточення 
INFO:     Started server process [1]
INFO:     Waiting for application startup.
ERROR:    Traceback (most recent call last):
  File "/usr/local/lib/python3.12/site-packages/starlette/routing.py", line 661, in lifespan
    async with self.lifespan_context(app) as maybe_state:
               ^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/contextlib.py", line 210, in __aenter__
    return await anext(self.gen)
           ^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/site-packages/fastapi/routing.py", line 265, in merged_lifespan
    async with nested_context(app) as maybe_nested_state:
               ^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/contextlib.py", line 210, in __aenter__
    return await anext(self.gen)
           ^^^^^^^^^^^^^^^^^^^^^
  File "/app/src/app/config.py", line 42, in lifespan
    raise RuntimeError(
RuntimeError: Змінна оточення APP_ENV не задана. Сервіс не стартує без неї: задайте APP_ENV в оточенні контейнера, наприклад APP_ENV=local.

ERROR:    Application startup failed. Exiting.
```

## Як зрозуміли

Перший рядок лога закінчується на «оточення» і далі порожньо, тобто `APP_ENV` у контейнер не прийшла. Рядок з `RuntimeError` прямо каже причину: сервіс вимагає `APP_ENV` на старті. Процес стартував і впав на `Waiting for application startup`, тобто падає перевірка оточення в `lifespan`. Збірка і код ендпойнтів тут ні до чого. Тести на цій зміні були зелені, 53 passed, бо вони не піднімають сервер.

## Відкат

Спершу я повернув робочу версію і лише потім розбирався. Відкат це запуск попереднього тега, образ 0.1.0 лежить у GHCR незмінним:

```bash
docker run --rm -d -p 8000:8000 --name rollback ghcr.io/nrm-eng/engineering-culture-nikitchuk-kn42:v0.1.0
curl http://127.0.0.1:8000/health
```

Відповідь:

```
{"status":"ok","version":"0.1.0"}
```

Зелений `/health` на 0.1.0 був о 11:13:04. Від першого запуску 0.1.1 до нього пройшла 21 секунда, тобто менше 1 хвилини. Прапорець `-d` я додав, щоб контейнер працював у фоні і `curl` можна було запустити в тому самому терміналі.

## Що далі

0.1.1 запускається правильно, якщо передати `APP_ENV`. Це той самий образ, який щойно падав, змінилась лише конфігурація:

```bash
docker run --rm -d -p 8000:8000 -e APP_ENV=production --name fixed ghcr.io/nrm-eng/engineering-culture-nikitchuk-kn42:v0.1.1
curl http://127.0.0.1:8000/health
```

Відповідь `{"status":"ok","version":"0.1.1"}`, у лозі `Стартує Starter Service, оточення production`.

У README тепер стоїть команда з `v0.1.1` і `-e APP_ENV=production`. Я перевірив її сам, вона дає зелений `/health`, і вона показує, що без `APP_ENV` остання версія не стартує.

## Що зробили б інакше

У release notes 0.1.1 я б першим рядком написав готову команду `docker run` з `-e APP_ENV=...`. Тоді той, хто оновлюється, не запустив би 0.1.1 старою командою, бо одного опису зміни для цього мало. Ще я б додав у CI крок, який піднімає зібраний образ і чекає `/health`: такий крок упав би на pull request #29, хоча тести були зелені.
