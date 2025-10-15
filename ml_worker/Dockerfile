# Шаг 1: Используем официальный, легковесный образ Python.
# python:3.11-slim-bookworm - это стабильная версия Python 3.11 на базе последней версии Debian.
FROM python:3.11-slim-bookworm

# Шаг 2: Устанавливаем переменные окружения для улучшения работы Python в Docker.
ENV PYTHONDONTWRITEBYTECODE 1  # Не создавать .pyc файлы, чтобы контейнер был чище.
ENV PYTHONUNBUFFERED 1         # Выводить логи сразу, без буферизации, что важно для отладки.

# Шаг 3: Устанавливаем системные зависимости.
# ЭТО САМЫЙ ВАЖНЫЙ ШАГ: Устанавливаем GDAL, который необходим для работы rasterio и geopandas.
# build-essential нужен для компиляции некоторых пакетов, если у pip не найдется готовой версии.
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    libgdal-dev \
    gdal-bin \
    build-essential && \
    rm -rf /var/lib/apt/lists/*

# Шаг 4: Устанавливаем рабочую директорию внутри контейнера.
WORKDIR /app

# Шаг 5: Копируем только файл с зависимостями и устанавливаем их.
# Этот шаг кэшируется Docker'ом. Если requirements.txt не меняется,
# Docker не будет переустанавливать пакеты при каждой сборке, что сильно ускоряет процесс.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Шаг 6: Копируем весь остальной код приложения в рабочую директорию.
COPY . .

# Шаг 7: Указываем команду, которая будет выполняться при запуске контейнера.
# Это та же команда, которую вы использовали бы для локального запуска воркера.
CMD ["celery", "-A", "celery_app", "worker", "--loglevel=info"]