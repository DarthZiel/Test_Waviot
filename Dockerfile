FROM python:3.13-slim

WORKDIR /app

# Устанавливаем зависимости для postgresql-client
RUN apt-get update && apt-get install -y --no-install-recommends \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Копируем файлы зависимостей для кэширования
COPY pyproject.toml uv.lock /app/

# Устанавливаем UV и зависимости глобально
RUN pip install uv \
    && uv pip compile pyproject.toml -o requirements.txt \
    && uv pip install --system --no-cache-dir -r requirements.txt

# Копируем остальной код приложения
COPY . /app

# Открываем порт для Gunicorn
EXPOSE 8000

# Указываем команду по умолчанию (будет переопределена в docker-compose.yml)
CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000"]