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

Якщо відповіді немає, перевірити, чи контейнер узагалі працює:

```bash
docker ps --filter name=helpdesk
```

## Де логи

`make run` пише логи в той самий термінал. Логи контейнера:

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
