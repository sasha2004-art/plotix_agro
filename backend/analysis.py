import os
import json
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status, Header, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session

import crud
import schemas
from database import SessionLocal
from auth import get_current_user
# 1. Изменяем импорт, чтобы он соответствовал новому имени задачи-прокси
from tasks import trigger_fast_analysis_task, trigger_detailed_analysis_task
from websocket_manager import manager

router = APIRouter(
    prefix="/analysis",
    tags=["Analysis"]
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
        
class WorkerCallbackData(BaseModel):
    analysis_id: UUID
    status: str
    result_data: dict | None = None

@router.post("/fast/{field_id}", response_model=schemas.AnalysisRequestResponse, status_code=status.HTTP_202_ACCEPTED)
def start_fast_analysis(
    field_id: int,
    search_days: int = Query(14, ge=1, le=365), 
    db: Session = Depends(get_db),
    current_user: schemas.UserOut = Depends(get_current_user)
):
    """
    Запускает быстрый анализ поля, создавая задачу в Celery.
    """
    field = crud.get_field_by_id(db, field_id)
    if not field:
        raise HTTPException(status_code=404, detail="Field not found")
    
    if field.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to analyze this field")

    # 1. Сначала создаем запись о задаче в нашей БД
    analysis_record = crud.create_analysis_result(
        db=db, 
        field_id=field_id, 
        analysis_type="FAST"
        # task_id из Celery будет добавлен позже, если нужно, но UUID из БД - наш главный ключ
    )
    
    # 2. Парсим геометрию из строки в dict
    try:
        geometry_dict = json.loads(field.geometry)
    except json.JSONDecodeError:
        # В случае ошибки, обновляем статус анализа на FAILED
        crud.update_analysis_status(db, analysis_id=analysis_record.id, status="FAILED", result_data={"error": "Invalid geometry format"})
        raise HTTPException(status_code=500, detail="Could not parse field geometry.")

    # 3. Отправляем задачу в Celery, передавая все нужные данные
    celery_task = trigger_fast_analysis_task.delay(
        str(analysis_record.id),
        field.id,
        geometry_dict,
        search_days  # <-- Новый аргумент
    )
    
    # 4. Обновляем запись, добавляя ID задачи Celery
    crud.update_celery_task_id(db, analysis_id=analysis_record.id, celery_task_id=celery_task.id)

    return {"message": "Fast analysis started", "task_id": analysis_record.id}


@router.post("/detailed/{field_id}", response_model=schemas.AnalysisRequestResponse, status_code=status.HTTP_202_ACCEPTED)
def start_detailed_analysis(
    field_id: int,
    db: Session = Depends(get_db),
    current_user: schemas.UserOut = Depends(get_current_user)
):
    """
    Запускает детальный анализ поля, создавая задачу в Celery.
    """
    field = crud.get_field_by_id(db, field_id)
    if not field:
        raise HTTPException(status_code=404, detail="Field not found")

    if field.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to analyze this field")

    analysis_record = crud.create_analysis_result(
        db=db, 
        field_id=field_id, 
        analysis_type="DETAILED"
    )

    try:
        geometry_dict = json.loads(field.geometry)
    except json.JSONDecodeError:
        crud.update_analysis_status(db, analysis_id=analysis_record.id, status="FAILED", result_data={"error": "Invalid geometry format"})
        raise HTTPException(status_code=500, detail="Could not parse field geometry.")

    celery_task = trigger_detailed_analysis_task.delay(
        str(analysis_record.id),
        field.id,
        geometry_dict
    )
    
    crud.update_celery_task_id(db, analysis_id=analysis_record.id, celery_task_id=celery_task.id)
    
    return {"message": "Detailed analysis started", "task_id": analysis_record.id}

@router.post("/callback", status_code=status.HTTP_200_OK)
async def analysis_callback(
    data: WorkerCallbackData,
    x_worker_token: str = Header(None), # Используем Header(None), чтобы избежать ошибки при отсутствии заголовка
    db: Session = Depends(get_db)
):
    """
    Этот эндпоинт принимает результаты от ML-воркера.
    """
    WORKER_SECRET = os.getenv("WORKER_SECRET_TOKEN")
    if not WORKER_SECRET or x_worker_token != WORKER_SECRET:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid worker token")

    # 1. Обновляем статус в БД
    updated_analysis = crud.update_analysis_status(
        db, 
        analysis_id=data.analysis_id,
        status=data.status,
        result_data=data.result_data
    )

    if not updated_analysis:
        print(f"Callback received for unknown analysis_id: {data.analysis_id}")
        return {"message": "Callback received for unknown analysis."}
        
    # 2. Отправляем уведомление пользователю через WebSocket
    owner_id = updated_analysis.field.owner_id
    
    # Формируем сообщение для фронтенда согласно брифу
    event_type = "fast_analysis_complete" if updated_analysis.analysis_type == 'FAST' else "detailed_analysis_complete"
    
    websocket_message = {
        "event": event_type,
        "task_id": str(updated_analysis.id),
        "field_id": updated_analysis.field_id,
        "status": updated_analysis.status,
        "result": updated_analysis.result_data
    }
    await manager.send_personal_message(json.dumps(websocket_message), owner_id)

    return {"message": "Callback processed successfully."}