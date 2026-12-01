import os
from celery import Celery

url = os.getenv("CELERY_BROKER_URL", "redis://redis:6379/0")
app = Celery(
    'tasks',
    broker=url,
    backend=os.getenv("CELERY_RESULT_BACKEND", url),
    include=['tasks'],
)
app.conf.update(
    broker_connection_retry_on_startup=True,
    task_track_started=True,
)
