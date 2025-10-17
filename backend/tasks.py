from celery import shared_task
import json
from sqlalchemy.orm import Session

# ВАЖНО: Это просто "объявление" задачи для бэкенда.
# Реальная логика будет в ml_worker. Имена должны совпадать.

@shared_task(name="run_fast_analysis_task")
def trigger_fast_analysis_task(analysis_id: str, field_id: int, geometry: dict, search_days: int):
    print(f"Task {analysis_id} for field {field_id} (search: {search_days} days) sent to queue.")
    return f"Task {analysis_id} sent."

# --- ИЗМЕНЕНА СИГНАТУРА ЗАДАЧИ ---
@shared_task(name="run_detailed_analysis_task")
def trigger_detailed_analysis_task(analysis_id: str, field_id: int, geometry: dict, last_analysis_date_str: str | None = None):
    """Заглушка для детального анализа с правильными аргументами."""
    print(f"Detailed task {analysis_id} for field {field_id} sent to queue. Last analysis: {last_analysis_date_str}")
    return f"Detailed task {analysis_id} sent."
# --- КОНЕЦ ИЗМЕНЕНИЯ ---

# --- ДОБАВЛЕНА НОВАЯ ЗАДАЧА ---
@shared_task(name="backend.tasks.check_fields_for_monitoring")
def check_fields_for_monitoring():
    """
    Периодическая задача, которая ищет поля с включенным мониторингом
    и запускает для них анализ, если необходимо.
    """
    print("PERIODIC TASK: Starting check for fields with enabled monitoring...")
    db = SessionLocal()
    try:
        monitored_fields = crud.get_monitored_fields(db)
        print(f"PERIODIC TASK: Found {len(monitored_fields)} fields to check.")
        
        for field in monitored_fields:
            print(f"PERIODIC TASK: Checking field ID {field.id} ('{field.name}').")
            
            # 1. Создаем запись анализа в БД
            analysis_record = crud.create_analysis_result(
                db=db, 
                field_id=field.id, 
                analysis_type="MONITORING"
            )
            
            # 2. Подготавливаем данные для воркера
            geometry_dict = json.loads(field.geometry)
            last_analysis_date_str = field.last_analysis_at.isoformat() if field.last_analysis_at else None

            # 3. Запускаем задачу в Celery, передавая ID новой записи и дату
            celery_task = trigger_detailed_analysis_task.delay(
                str(analysis_record.id),
                field.id,
                geometry_dict,
                last_analysis_date_str
            )
            
            # 4. Сохраняем ID задачи Celery в нашей записи
            crud.update_celery_task_id(db, analysis_id=analysis_record.id, celery_task_id=celery_task.id)
            print(f"PERIODIC TASK: Task created for field {field.id} with analysis ID {analysis_record.id}.")

    finally:
        db.close()
    
    return f"Monitoring check complete. Checked {len(monitored_fields)} fields."
# --- КОНЕЦ ДОБАВЛЕННОГО БЛОКА ---