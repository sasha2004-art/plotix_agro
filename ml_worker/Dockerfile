# Шаг 1: Используем официальный, легковесный образ Python.
# python:3.11-slim-bookworm - это Python 3.11 на базе последней стабильной версии Debian.
FROM python:3.11-slim-bookworm

# Устанавливаем переменные окружения для улучшения работы Python в Docker
ENV PYTHONDONTWRITEBYTECODE 1  # Не создавать .pyc файлы
ENV PYTHONUNBUFFERED 1         # Выводить логи сразу, без буферизации

# Шаг 2: Устанавливаем системные зависимости.
# Библиотеки rasterio и geopandas требуют наличия GDAL в системе.
# build-essential нужен для компиляции некоторых пакетов, если нет готовых.
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    libgdal-dev \
    gdal-bin \
    build-essential && \
    rm -rf /var/lib/apt/lists/*

# Шаг 3: Устанавливаем рабочую директорию внутри контейнера.
WORKDIR /app

# Шаг 4: Копируем только файл с зависимостями и устанавливаем их.
# Этот шаг кэшируется Docker'ом. Если requirements.txt не меняется,
# Docker не будет переустанавливать пакеты при каждой сборке, что сильно ускоряет процесс.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Шаг 5: Копируем весь остальной код приложения в рабочую директорию.
COPY . .

# Шаг 6: Указываем команду, которая будет выполняться при запуске контейнера.
# Это та же команда, которую вы использовали для локального запуска воркера.
CMD ["celery", "-A", "celery_app", "worker", "--loglevel=info"]