import uuid
from datetime import datetime
from sqlalchemy.orm import Session 
import models
import schemas

# --- User CRUD ---
def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()

def create_user(db: Session, email: str, full_name: str, hashed_password: str):
    db_user = models.User(email=email, full_name=full_name, hashed_password=hashed_password)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

# --- Field CRUD ---
def get_field_by_id(db: Session, field_id: int):
    return db.query(models.Field).filter(models.Field.id == field_id).first()

def get_fields_by_owner(db: Session, owner_id: int):
    return db.query(models.Field).filter(models.Field.owner_id == owner_id).all()

# --- ДОБАВЛЕНА НОВАЯ ФУНКЦИЯ ---
def get_monitored_fields(db: Session) -> list[models.Field]:
    """Возвращает список всех полей с включенным мониторингом."""
    return db.query(models.Field).filter(models.Field.monitoring_enabled == True).all()
# --- КОНЕЦ ДОБАВЛЕННОГО БЛОКА ---

def create_field(db: Session, owner_id: int, name: str, crop: str | None, geometry: str, area_hectares: float):
    db_field = models.Field(
        owner_id=owner_id, 
        name=name, 
        crop=crop,
        geometry=geometry, 
        area_hectares=area_hectares
    )
    db.add(db_field)
    db.commit()
    db.refresh(db_field)
    return db_field


def update_field(db: Session, field_id: int, field_data: schemas.FieldUpdate):
    """Обновляет данные поля."""
    db_field = get_field_by_id(db, field_id)
    if not db_field:
        return None

    update_data = field_data.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(db_field, key, value)

    db.commit()
    db.refresh(db_field)
    return db_field


def delete_field(db: Session, field_id: int):
    """Удаляет поле."""
    db_field = get_field_by_id(db, field_id)
    if not db_field:
        return None
    db.delete(db_field)
    db.commit()
    return db_field

def get_analysis_by_id(db: Session, analysis_id: uuid.UUID):
    """Возвращает один экземпляр AnalysisResult по его UUID."""
    return db.query(models.AnalysisResult).filter(models.AnalysisResult.id == analysis_id).first()

# --- Analysis CRUD ---
def create_analysis_result(db: Session, field_id: int, analysis_type: str) -> models.AnalysisResult:
    """Создает новую запись для результата анализа, БЕЗ celery_task_id."""
    db_analysis = models.AnalysisResult(
        field_id=field_id,
        analysis_type=analysis_type,
        status="PENDING"
    )
    db.add(db_analysis)
    db.commit()
    db.refresh(db_analysis)
    return db_analysis

def update_celery_task_id(db: Session, analysis_id: uuid.UUID, celery_task_id: str):
    """Обновляет запись анализа, добавляя ID задачи Celery."""
    db_analysis = db.query(models.AnalysisResult).filter(models.AnalysisResult.id == analysis_id).first()
    if db_analysis:
        db_analysis.task_id = celery_task_id
        db.commit()
    return db_analysis

def update_analysis_status(db: Session, analysis_id: uuid.UUID, status: str, result_data: dict | None = None) -> models.AnalysisResult | None:
    """Обновляет статус и результат анализа."""
    
    db_analysis = (
        db.query(models.AnalysisResult)
        .filter(models.AnalysisResult.id == analysis_id)
        .with_for_update()
        .first()
    )

    if db_analysis:
        db_analysis.status = status
        if result_data:
            db_analysis.result_data = result_data
        if status in ["SUCCESS", "FAILED"]:
            db_analysis.completed_at = datetime.utcnow()
        
        # Шаг 2: Если анализ ДЕТАЛЬНЫЙ и УСПЕШНЫЙ, обновляем статус и дату на самом поле
        if (
            status == "SUCCESS" 
            and db_analysis.analysis_type in ["DETAILED", "MONITORING"] # <-- ИЗМЕНЕНИЕ
            and result_data 
            and 'health_status' in result_data
        ):
            if db_analysis.field:
                db_analysis.field.last_health_status = result_data['health_status']
                db_analysis.field.last_analysis_at = db_analysis.completed_at # <-- ДОБАВЛЕНО

        # Шаг 3: Коммитим изменения. 
        db.commit()
        
        # Шаг 4: Обновляем объект в сессии.
        db.refresh(db_analysis) 

    return db_analysis

def delete_analysis_result(db: Session, analysis_id: uuid.UUID):
    """Удаляет запись анализа по ID."""
    db_analysis = get_analysis_by_id(db, analysis_id)
    if db_analysis:
        db.delete(db_analysis)
        db.commit()
# --- КОНЕЦ ДОБАВЛЕННОГО БЛОКА ---

def get_analyses_by_field_id(db: Session, field_id: int) -> list[models.AnalysisResult]:
    """Возвращает историю анализов для конкретного поля, от новых к старым."""
    return (
        db.query(models.AnalysisResult)
        .filter(models.AnalysisResult.field_id == field_id)
        .order_by(models.AnalysisResult.created_at.desc())
        .all()
    )