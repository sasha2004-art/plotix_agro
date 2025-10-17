# backend/celery_app.py

import os
from celery import Celery
from dotenv import load_dotenv

load_dotenv()

# URL брокера Redis берется из переменных окружения
# В вашем случае, на Railway это будет переменная окружения,
# которую вы настроите для подключения к вашему Redis инстансу.
celery_broker_url = os.getenv("CELERY_BROKER_URL", "redis://localhost:6379/0")
celery_result_backend = os.getenv("CELERY_RESULT_BACKEND", "redis://localhost:6379/0")

# Создаем экземпляр Celery
# Имя 'tasks' будет использоваться как префикс для имен задач
celery_app = Celery(
    'tasks',
    broker=celery_broker_url,
    backend=celery_result_backend,
    include=['backend.tasks'] # Указываем, где искать задачи
)

# Опциональная конфигурация
celery_app.conf.update(
    task_track_started=True,
)