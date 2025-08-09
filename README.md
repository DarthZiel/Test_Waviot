# Запуск проекта

Тестовое задание для waviot

## Локальный запуск проекта

### 1. Клонировать репозиторий
```bash
git clone https://github.com/DarthZiel/Test_Waviot.git
cd Test_Waviot
```
### 2. Создать файл .env
```
DJANGO_ENV=prod
DEBUG=True
SECRET_KEY=your_secret_key
POSTGRES_DB=mydatabase
POSTGRES_USER=myuser
POSTGRES_PASSWORD=mypassword
POSTGRES_HOST=db
POSTGRES_PORT=5432
```

### Запустить в Docker

```docker compose up --build```

После успешного запуска:

Документация API: http://127.0.0.1:8000/swagger/


## Запросы

### 1. Регистрация
```
curl -X POST http://localhost:8000/api/v1/auth/register/ \
-H "Content-Type: application/json" \
-d '{
  "username": "testuser",
  "password": "testpass123",
  "password2": "testpass123"
}'
```
### 2. Логин (получение токена)

curl -X POST http://localhost:8000/api/v1/auth/token/ \
-H "Content-Type: application/json" \
-d '{
  "username": "testuser",
  "password": "testpass123"
}'

### 3. Добавление задачи

```curl -X POST http://localhost:8000/api/v1/tasks/ \
-H "Content-Type: application/json" \
-H "Authorization: Bearer jwt_access_token" \
-d '{
  "title": "Сходить в магазин",
  "description": "Купить хлеб и молоко",
  "status": "pending"
}'
```

### 4. Получение списка задач с фильтром

```
curl -X GET "http://localhost:8000/api/v1/tasks/?status=pending" \
-H "Authorization: Bearer jwt_access_token"
```


## Запуск тестов

docker compose run --rm web pytest --cov=.

## Архитектура

Бэкенд и БД обернуты в докер через docker-compose. Бэкенд запускается через gunicorn и проксируется через nginx
