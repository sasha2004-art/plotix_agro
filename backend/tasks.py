from celery import shared_task
import time

# ВАЖНО: Это просто "объявление" задачи для бэкенда.
# Реальная логика будет в ml_worker. Имена должны совпадать.

@shared_task(name="run_fast_analysis_task")
def trigger_fast_analysis_task(analysis_id: str, field_id: int, geometry: dict):
    """
    Эта функция-заглушка. Бэкенд будет вызывать ее, чтобы отправить
    задачу в очередь. ML-воркер будет слушать очередь и выполнять
    реальную задачу с таким же именем.
    """
    print(f"Task {analysis_id} for field {field_id} has been sent to the queue.")
    # Никакой логики здесь не нужно, это просто прокси
    return f"Task {analysis_id} sent."


@shared_task(name="run_detailed_analysis_task")
def trigger_detailed_analysis_task(analysis_id: str, field_id: int, geometry: dict):
    """Заглушка для детального анализа."""
    print(f"Detailed task {analysis_id} for field {field_id} sent to queue.")
    return f"Detailed task {analysis_id} sent."