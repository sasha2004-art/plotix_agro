import uuid
from datetime import datetime
from sqlalchemy.orm import Session
import models

# --- User CRUD (без изменений) ---
def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()

def create_user(db: Session, email: str, full_name: str, hashed_password: str):
    db_user = models.User(email=email, full_name=full_name, hashed_password=hashed_password)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

# --- Field CRUD (добавлены update и delete) ---
def get_field_by_id(db: Session, field_id: int):
    return db.query(models.Field).filter(models.Field.id == field_id).first()

def get_fields_by_owner(db: Session, owner_id: int):
    return db.query(models.Field).filter(models.Field.owner_id == owner_id).all()

def create_field(db: Session, owner_id: int, name: str, geometry: str, area_hectares: float):
    db_field = models.Field(
        owner_id=owner_id, 
        name=name, 
        geometry=geometry, 
        area_hectares=area_hectares
    )
    db.add(db_field)
    db.commit()
    db.refresh(db_field)
    return db_field

def update_field(db: Session, field: models.Field, name: str, geometry: str, area_hectares: float) -> models.Field:
    """Обновляет данные существующего поля."""
    field.name = name
    field.geometry = geometry
    field.area_hectares = area_hectares
    db.commit()
    db.refresh(field)
    return field

def delete_field(db: Session, field: models.Field):
    """Удаляет поле из базы данных."""
    db.delete(field)
    db.commit()


# --- Analysis CRUD (без изменений) ---
def create_analysis_result(db: Session, field_id: int, analysis_type: str, celery_task_id: str) -> models.AnalysisResult:
    """Создает новую запись для результата анализа."""
    db_analysis = models.AnalysisResult(
        field_id=field_id,
        analysis_type=analysis_type,
        task_id=celery_task_id,
        status="PENDING"
    )
    db.add(db_analysis)
    db.commit()
    db.refresh(db_analysis)
    return db_analysis


def update_analysis_status(db: Session, analysis_id: uuid.UUID, status: str, result_data: dict = None) -> models.AnalysisResult | None:
    """Обновляет статус и результат анализа."""
    db_analysis = db.query(models.AnalysisResult).filter(models.AnalysisResult.id == analysis_id).first()
    if db_analysis:
        db_analysis.status = status
        if result_data:
            db_analysis.result_data = result_data
        if status in ["SUCCESS", "FAILED"]:
            db_analysis.completed_at = datetime.utcnow()
        db.commit()
        db.refresh(db_analysis)
    return db_analysis