import os
from celery import Celery
from dotenv import load_dotenv

load_dotenv()

celery_broker_url = os.getenv("CELERY_BROKER_URL")
celery_result_backend = os.getenv("CELERY_RESULT_BACKEND")

if not celery_broker_url:
    raise ValueError("CELERY_BROKER_URL is not set in environment variables")

celery_app = Celery(
    'tasks',
    broker=celery_broker_url,
    backend=celery_result_backend,
    # ВАЖНО: Указываем Celery, где искать файл с реализацией задач
    include=['tasks'] 
)
 
  