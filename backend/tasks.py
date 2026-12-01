from celery import shared_task

# ВАЖНО: Это просто "объявление" задачи для бэкенда.
# Реальная логика будет в ml_worker. Имена должны совпадать.

@shared_task(name="run_fast_analysis_task")
def trigger_fast_analysis_task(analysis_id: str, field_id: int, geometry: dict, search_days: int):
    print(f"Task {analysis_id} for field {field_id} (search: {search_days} days) sent to queue.")
    return f"Task {analysis_id} sent."

@shared_task(name="run_detailed_analysis_task")
def trigger_detailed_analysis_task(analysis_id: str, field_id: int, geometry: dict, analysis_date: str | None = None):
    """Заглушка для детального анализа с правильными аргументами."""
    print(f"Detailed task {analysis_id} for field {field_id} (date: {analysis_date}) sent to queue.")
    return f"Detailed task {analysis_id} sent."