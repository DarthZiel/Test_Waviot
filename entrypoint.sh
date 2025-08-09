#!/bin/bash

echo "POSTGRES_DB=$POSTGRES_DB"
echo "POSTGRES_USER=$POSTGRES_USER"
echo "POSTGRES_PASSWORD=$POSTGRES_PASSWORD"

echo "Ожидание готовности базы данных..."
while ! pg_isready -h $POSTGRES_HOST -p $POSTGRES_PORT -U $POSTGRES_USER -d $POSTGRES_DB; do
  echo "База данных недоступна, ждем 1 секунду..."
  sleep 1
done
echo "База данных готова!"

# Выполняем миграции
echo "Запуск миграций..."
python manage.py migrate

# Запускаем Gunicorn
echo "Запуск Gunicorn..."
exec gunicorn config.wsgi:application --bind 0.0.0.0:8000