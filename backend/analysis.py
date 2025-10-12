from fastapi import APIRouter, Depends, BackgroundTasks, HTTPException
from sqlalchemy.orm import Session
import tasks # Наш новый файл с задачами
import crud
from database import SessionLocal

router = APIRouter(
    prefix="/analysis",
    tags=["Analysis"]
)

# Зависимость для получения сессии БД
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/fast/{field_id}")
def start_fast_analysis(
    field_id: int,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Запускает быстрый анализ поля в фоновом режиме.
    """
    # Проверяем, существует ли поле (в будущем нужно будет добавить проверку владельца)
    field = crud.get_field_by_id(db, field_id)
    if not field:
        raise HTTPException(status_code=404, detail="Field not found")

    # Добавляем задачу в фон
    background_tasks.add_task(tasks.run_fast_analysis_task, field_id, db)
    
    return {"message": "Fast analysis has been started in the background."}

@router.post("/detailed/{field_id}")
def start_detailed_analysis(
    field_id: int,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Запускает детальный анализ поля в фоновом режиме.
    """
    field = crud.get_field_by_id(db, field_id)
    if not field:
        raise HTTPException(status_code=404, detail="Field not found")

    background_tasks.add_task(tasks.run_detailed_analysis_task, field_id, db)

    return {"message": "Detailed analysis has been started in the background."}