# Шаг 1: Используем официальный, легковесный образ Python.
FROM python:3.11-slim-bookworm

# Шаг 2: Устанавливаем переменные окружения.
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

# Шаг 3: Устанавливаем системные зависимости (GDAL).
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    libgdal-dev \
    gdal-bin \
    build-essential && \
    rm -rf /var/lib/apt/lists/*

# --- НОВЫЙ ШАГ 3.1: Создаем пользователя для безопасного запуска ---
# Создаем группу и пользователя 'appuser', чтобы не работать под root.
RUN groupadd -r appuser && useradd --no-log-init -r -g appuser appuser

# Шаг 4: Устанавливаем рабочую директорию.
WORKDIR /app

# Шаг 5: Копируем файл с зависимостями.
COPY requirements.txt .

# --- НОВЫЙ ШАГ 6: Устанавливаем владельца для /app и ставим зависимости ---
# Устанавливаем владельца, чтобы наш 'appuser' мог работать в этой папке.
RUN chown appuser:appuser /app
# Устанавливаем зависимости от имени root, так как это системное действие.
RUN pip install --no-cache-dir -r requirements.txt

# Шаг 7: Копируем остальной код и устанавливаем владельца.
COPY . .
RUN chown -R appuser:appuser /app

# --- НОВЫЙ ШАГ 8: Добавляем инструкцию HEALTHCHECK ---
# Эта инструкция говорит Docker'у (и Railway), как проверять "здоровье" контейнера.
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
  CMD celery -A celery_app inspect ping

# Шаг 9: Переключаемся на нашего непривилегированного пользователя.
USER appuser

# Шаг 10: Указываем команду для запуска. Теперь она будет выполняться от имени 'appuser'.
CMD ["celery", "-A", "celery_app", "worker", "--loglevel=info", "--concurrency=4"]