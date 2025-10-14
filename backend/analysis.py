# backend/analysis.py

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

import crud
import schemas
from database import SessionLocal, Base
from auth import get_current_user
from tasks import run_fast_analysis_task, run_detailed_analysis_task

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

@router.post("/fast/{field_id}", response_model=schemas.AnalysisRequestResponse, status_code=status.HTTP_202_ACCEPTED)
def start_fast_analysis(
    field_id: int,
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

    # 1. Отправляем задачу в Celery
    celery_task = run_fast_analysis_task.delay(field_id) # .delay() - это магия Celery
    
    # 2. Создаем запись о задаче в нашей БД
    analysis_record = crud.create_analysis_result(
        db=db, 
        field_id=field_id, 
        analysis_type="FAST", 
        celery_task_id=celery_task.id
    )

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

    celery_task = run_detailed_analysis_task.delay(field_id)
    
    analysis_record = crud.create_analysis_result(
        db=db, 
        field_id=field_id, 
        analysis_type="DETAILED",
        celery_task_id=celery_task.id
    )
    
    return {"message": "Detailed analysis started", "task_id": analysis_record.id}