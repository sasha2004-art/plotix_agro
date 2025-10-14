# backend/tasks.py

# Вместо прямого импорта celery_app, мы получаем его через shared_task,
# чтобы избежать циклических импортов.
from celery import shared_task
import time

# ВАЖНО: Это просто "объявление" задачи для бэкенда.
# Реальная логика будет в ml_worker. Имена должны совпадать.

@shared_task(name="run_fast_analysis_task")
def run_fast_analysis_task(analysis_id: str):
    """
    Эта функция-заглушка. Бэкенд будет вызывать ее, чтобы отправить
    задачу в очередь. ML-воркер будет слушать очередь и выполнять
    реальную задачу с таким же именем.
    """
    print(f"Task for analysis_id: {analysis_id} has been sent to the queue.")
    # Имитация того, что задача где-то выполняется
    # В реальном воркере здесь будет ML-логика.
    time.sleep(15) 
    print(f"Task for analysis_id: {analysis_id} is notionally complete.")
    # В будущем, ML-воркер после выполнения вызовет callback эндпоинт на бэкенде.
    return f"Fast analysis complete for {analysis_id}"


@shared_task(name="run_detailed_analysis_task")
def run_detailed_analysis_task(analysis_id: str):
    """Заглушка для детального анализа."""
    print(f"Detailed task for analysis_id: {analysis_id} sent to queue.")
    time.sleep(60)
    print(f"Detailed task for analysis_id: {analysis_id} is notionally complete.")
    return f"Detailed analysis complete for {analysis_id}"