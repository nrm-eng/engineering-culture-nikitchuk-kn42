# Runbook

Команди для того, у кого сервіс вже зламався. Пояснення до них у README.

## Як запустити

З коду, у корені репозиторію:

```bash
sed 's/^APP_ENV=$/APP_ENV=local/' .env.example > .env
make run
```

З образу в GHCR, у фоні, з іменем контейнера `helpdesk`:

```bash
docker run --rm -d -p 8000:8000 -e APP_ENV=production --name helpdesk ghcr.io/nrm-eng/engineering-culture-nikitchuk-kn42:v0.1.1
```

## Як перевірити, що сервіс живий

```bash
curl -s http://127.0.0.1:8000/health
```

Очікувано:

```json
{"status":"ok","version":"0.1.1"}
```

Той самий запит з кодом виходу 0 або 1, для скриптів і перевірки о третій ночі, і лічильники запитів з моменту старту:

```bash
python3 tools/healthcheck.py http://127.0.0.1:8000
curl -s http://127.0.0.1:8000/metrics
```

Якщо відповіді немає, перевірити, чи контейнер узагалі працює:

```bash
docker ps --filter name=helpdesk
```

## Де логи

Логи це JSON, один рядок на запит, з полями `ts`, `request_id`, `path`, `status` і `duration_ms`. `make run` пише їх у термінал, у файл їх зберігає `make run > service.log 2>&1`. Помилки за останній прогін і запит, на який скаржиться користувач, за його заголовком `X-Request-ID`:

```bash
grep '"status": 5' service.log | tail -5
grep '<request_id>' service.log
```

Логи контейнера:

```bash
docker logs --tail 50 helpdesk
```

Сервіс не стартує і в лозі `RuntimeError: Змінна оточення APP_ENV не задана`: у `.env` або в `docker run` бракує `APP_ENV`.

## Як відкотити реліз

Повний порядок і репетиція в [rollback.md](rollback.md). Відкат починається з цих двох команд:

```bash
docker stop helpdesk
docker run --rm -d -p 8000:8000 --name helpdesk ghcr.io/nrm-eng/engineering-culture-nikitchuk-kn42:v0.1.0
```
