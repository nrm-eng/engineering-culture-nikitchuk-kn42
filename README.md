[![CI](https://github.com/nrm-eng/engineering-culture-nikitchuk-kn42/actions/workflows/ci.yml/badge.svg)](https://github.com/nrm-eng/engineering-culture-nikitchuk-kn42/actions/workflows/ci.yml)

# Helpdesk кафедри

## Призначення

Це сервіс для заявок про технічні проблеми на кафедрі. Студент або викладач подає заявку: не вмикається комп'ютер, не пускає на лабораторний сервер, на машинах у класі немає потрібної програми. Кожна заявка отримує номер і статус. Черговий кафедри бачить список заявок, шукає і фільтрує їх, і стежить, щоб жодна не загубилась.

| Статус | Що означає |
| --- | --- |
| `new` | заявку подали, її ще ніхто не взяв |
| `in_progress` | черговий працює над проблемою |
| `done` | проблему виправили |

Заявки зберігаються в пам'яті процесу. Після перезапуску сервісу список порожній.

## Вимоги

- Python 3.12 або новіший
- `git` і GNU `make`
- `sed` і `curl`, вони вже є в Linux, macOS і Codespaces
- Docker, тільки для запуску з релізу і для `make build`

Якщо `make` або Python не ставиться, відкрийте репозиторій у GitHub Codespaces: Code, Codespaces, Create codespace on main. Там усе потрібне вже є.

## Запуск

### З коду

```bash
git clone https://github.com/nrm-eng/engineering-culture-nikitchuk-kn42.git
cd engineering-culture-nikitchuk-kn42
sed 's/^APP_ENV=$/APP_ENV=local/' .env.example > .env
make run
```

Третій рядок робить `.env` з `.env.example` і вписує `APP_ENV=local`: без цієї змінної сервіс не стартує. Він перезаписує `.env`, тому потрібен тільки перед першим запуском, далі достатньо `make run`. Перший `make run` сам створює `.venv` і ставить залежності, це займає хвилину. Поки працює `make run`, термінал зайнятий, тому перевіряйте з другого вікна:

```bash
curl http://127.0.0.1:8000/health
```

Очікувана відповідь:

```json
{"status":"ok","version":"0.1.1"}
```

Опис API відкривається на http://127.0.0.1:8000/docs.

### З релізу

Готовий образ кожної версії лежить у GitHub Container Registry. Для запуску потрібен тільки Docker:

```bash
docker run --rm -p 8000:8000 -e APP_ENV=production ghcr.io/nrm-eng/engineering-culture-nikitchuk-kn42:v0.1.1
```

Перевіряйте з другого терміналу, коли в лозі з'явиться `Application startup complete`. До цього `curl` відповідає `Empty reply from server`, це означає, що сервіс ще стартує. Перевірка та сама, `curl http://127.0.0.1:8000/health`. Без `-e APP_ENV` версія 0.1.1 не стартує, як я на це натрапив і відкотився, описано в [docs/rollback.md](docs/rollback.md).

### Перша заявка

```bash
curl -i -X POST http://127.0.0.1:8000/items \
  -H "Content-Type: application/json" \
  -d '{"title": "Не вмикається системний блок біля вікна", "description": "Натискаю кнопку живлення, нічого не відбувається"}'

curl http://127.0.0.1:8000/items
curl http://127.0.0.1:8000/items/1
```

`POST` відповідає `HTTP/1.1 201 Created`, у тілі заявка зі статусом `new` і полем `id`. Якщо ви вже створювали заявки, підставте це `id` в останню команду замість `1`.

| Ендпойнт | Що робить |
| --- | --- |
| `GET /health` | перевіряє, що сервіс живий |
| `GET /items` | показує всі заявки, `?q=слово` залишає тільки ті, де слово є в назві, `?status=new` тільки з цим статусом, `?sort=-created_at` спершу найновіші |
| `POST /items` | створює нову заявку, статус за замовчуванням `new`, опис до 2000 символів, понад 1000 заявок відповідь 507 |
| `GET /items/{id}` | показує одну заявку за номером, 404 якщо такої немає |
| `PATCH /items/{id}` | міняє `title`, `description` або `status`, не передані поля лишаються як були. 404 якщо такої заявки немає, 422 на порожню назву або `null` |
| `DELETE /items/{id}` | видаляє помилкову заявку, 404 якщо такої немає |
| `GET /summary` | текстове зведення заявок для розсилки, потрібен заголовок `X-Internal-Key`, без нього 401, без `INTERNAL_API_KEY` в оточенні 503. З'явився після релізу `v0.1.1`, тому в образі `v0.1.1` відповідає 404, перевіряйте його запуском з коду |
| `GET /metrics` | лічильники з моменту старту: `requests_total`, `errors_total` (тільки 5xx), `status_codes` і `duration_ms_p95`. Кожна відповідь сервісу має заголовок `X-Request-ID`, за ним запит шукається в лозі. З'явився після релізу `v0.1.1`, у цьому образі відповідає 404 |
| `GET /reports/summary` | скільки заявок у кожному статусі, наприклад `{"new": 2}` |
| `GET /reports/export.csv` | усі заявки у CSV, копія лягає в теку `exports/`. `?filename=назва.csv` задає ім'я копії: тільки ім'я файла `.csv` без тек, інакше 400 |

## Конфігурація

Налаштування лежать у `.env`, його я роблю з `.env.example` командою з розділу «Запуск». Порожній ключ означає стандартне значення з `src/app/config.py`. `.env` є в `.gitignore`, тому в репозиторій він не потрапляє.

| Змінна | Що задає | Стандартне значення |
| --- | --- | --- |
| `APP_ENV` | в якому оточенні працює сервіс, без неї сервіс не стартує | немає, задати обов'язково |
| `APP_NAME` | назва сервісу на сторінці `/docs` | `Starter Service` |
| `APP_HOST` | хост, на якому сервіс приймає запити | `127.0.0.1` |
| `APP_PORT` | порт, якщо 8000 зайнятий, ставлю інший | `8000` |
| `APP_LOG_LEVEL` | рівень логів uvicorn | `info` |
| `APP_RELOAD` | перезапуск після правок у коді, `make run` вмикає його сам | `0` |
| `INTERNAL_API_KEY` | ключ для `/summary`, той самий передає скрипт розсилки | немає, без нього `/summary` вимкнене |

## Тести

```bash
make test
make lint
```

`make test` закінчується рядком `78 passed`, `make lint` рядком `All checks passed!`. Ці ж команди запускає CI на кожному pull request.

## Документація

- Сайт документації: https://nrm-eng.github.io/engineering-culture-nikitchuk-kn42/
- Тека [docs/](docs/): [runbook](docs/runbook.md), [безпека](docs/security.md), [SLO](docs/slo.md), [відкат](docs/rollback.md), [рішення в ADR](docs/adr/), [CI](docs/ci.md)
- Правила роботи, Definition of Done, гілки і коміти: [CONTRIBUTING.md](CONTRIBUTING.md)
- Зміни між версіями: [CHANGELOG.md](CHANGELOG.md)

Репозиторій публічний. Усі заявки в прикладах і тестах я вигадав, тут немає прізвищ, контактів, назв реальних кафедр і номерів аудиторій.
