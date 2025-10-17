# backend/celery_app.py

import os
from celery import Celery
from dotenv import load_dotenv
from datetime import timedelta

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

# --- ДОБАВЛЕННЫЙ БЛОК: НАСТРОЙКА CELERY BEAT ---
celery_app.conf.beat_schedule = {
    'check-monitoring-every-24-hours': {
        'task': 'backend.tasks.check_fields_for_monitoring',
        # Запускаем каждые 24 часа. Для тестирования можно заменить на timedelta(minutes=1)
        'schedule': timedelta(hours=24), 
    },
}
# --- КОНЕЦ ДОБАВЛЕННОГО БЛОКА ---

celery_app.conf.update(
    task_track_started=True,
)