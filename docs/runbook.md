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

## Сервіс відповідає 500

Так виглядав інцидент 2026-12-19, розбір у [postmortems/2026-12-19-items-500-zero-division.md](postmortems/2026-12-19-items-500-zero-division.md). `tools/healthcheck.py` при цьому може давати 0: `/health` живий, падає інший ендпойнт.

Як побачити: `errors_total` на `/metrics` більший за нуль, у лозі рядки зі статусом 500. Звідки, з якого моменту і через що:

```bash
curl -s http://127.0.0.1:8000/metrics
grep '"status": 500' service.log | head -1
grep '"status": 500' service.log | grep -o '"path": "[^"]*"' | sort | uniq -c
grep '"status": 500' service.log | grep -o '"error": "[^"]*"' | sort | uniq -c
grep -m1 -A60 'Traceback' service.log | grep 'src/app'
```

Що зробити першим: зупинити шкоду, причину розбирати потім. Якщо 500 почались після злиття pull request, відкотіть його коміт у гілці і злийте відкат через pull request, прямий push у `main` захист не пропустить:

```bash
git log --oneline -5 main
git checkout -b fix/revert-<що>
git revert --no-edit <хеш коміту>
```

Після злиття перезапустіть сервіс і переконайтесь, що 500 немає навіть після 90 секунд роботи:

```bash
python3 tools/healthcheck.py http://127.0.0.1:8000
python3 tools/load.py --seconds 120
```
