FROM python:3.12-slim

WORKDIR /app

# Конфігурація приходить тільки зі змінних оточення. PYTHONPATH потрібен, бо код
# лежить у src/app і пакет в образ не ставиться. APP_HOST=0.0.0.0, бо адреса
# 127.0.0.1 усередині контейнера означає сам контейнер, і ззовні сервіс не видно.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src \
    APP_HOST=0.0.0.0

# Залежності окремим шаром до коду: якщо requirements.txt не мінявся, цей шар
# береться з кешу, і зміна коду перезбирає тільки шар з src/.
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# В образ їде тільки код, без .env і решти репозиторію.
COPY src/ ./src/

# Процес працює від звичайного користувача, не від root.
RUN useradd --create-home --uid 1000 app && chown -R app:app /app
USER app

# Та сама команда, що й у make run: хост і порт беруться зі змінних оточення.
EXPOSE 8000
CMD ["python", "-m", "app"]
