import json
from typing import List
from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session
from pyproj import Geod, Proj
from shapely.geometry import shape

import crud
import schemas
from auth import get_current_user
from database import SessionLocal

router = APIRouter(
    prefix="/fields",
    tags=["Fields"]
)

# Зависимость для получения сессии БД
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def calculate_area_hectares(geojson_geometry: dict) -> float:
    """Рассчитывает площадь геометрии в гектарах."""
    try:
        s = shape(geojson_geometry)
        
        # Используем WGS84 эллипсоид для точного расчета
        geod = Geod(ellps='WGS84')
        area_m2, _ = geod.geometry_area_perimeter(s)
        
        # Конвертируем метры^2 в гектары
        return abs(area_m2 / 10000.0)
    except Exception:
        return 0.0

@router.post("/", response_model=schemas.FieldOut)
def create_field(
    field_data: schemas.FieldCreate,
    db: Session = Depends(get_db),
    current_user: schemas.UserOut = Depends(get_current_user)
):
    """
    Создает новое поле для текущего пользователя.
    """
    # Преобразуем геометрию в строку для сохранения
    geometry_str = json.dumps(field_data.geometry)
    
    # Рассчитываем площадь
    area = calculate_area_hectares(field_data.geometry)
    if area == 0.0:
        raise HTTPException(status_code=400, detail="Invalid geometry for area calculation")

    created_field = crud.create_field(
        db=db,
        owner_id=current_user.id,
        name=field_data.name,
        crop=field_data.crop,
        geometry=geometry_str,
        area_hectares=area
    )
    return created_field

@router.get("/", response_model=List[schemas.FieldOut])
def read_user_fields(
    db: Session = Depends(get_db),
    current_user: schemas.UserOut = Depends(get_current_user)
):
    """
    Возвращает список всех полей текущего пользователя.
    """
    fields = crud.get_fields_by_owner(db, owner_id=current_user.id)
    return fields


@router.get("/{field_id}/analyses", response_model=List[schemas.AnalysisResultOut])
def read_field_analysis_history(
    field_id: int,
    db: Session = Depends(get_db),
    current_user: schemas.UserOut = Depends(get_current_user)
):
    """
    Возвращает историю анализов для указанного поля.
    """
    # Сначала получаем поле, чтобы убедиться, что оно принадлежит текущему пользователю
    field = crud.get_field_by_id(db, field_id)
    if not field:
        raise HTTPException(status_code=404, detail="Field not found")
    
    if field.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to view this field's history")

    history = crud.get_analyses_by_field_id(db, field_id=field_id)
    return history


@router.patch("/{field_id}", response_model=schemas.FieldOut)
def update_field_details(
    field_id: int,
    field_data: schemas.FieldUpdate,
    db: Session = Depends(get_db),
    current_user: schemas.UserOut = Depends(get_current_user)
):
    """Обновляет название и/или культуру поля."""
    field = crud.get_field_by_id(db, field_id)
    if not field:
        raise HTTPException(status_code=404, detail="Field not found")

    if field.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to update this field")

    updated_field = crud.update_field(db=db, field_id=field_id, field_data=field_data)
    if not updated_field:
        raise HTTPException(status_code=404, detail="Field not found")
    return updated_field

# --- ДОБАВЛЕН НОВЫЙ ЭНДПОИНТ ---
@router.patch("/{field_id}/monitoring", response_model=schemas.FieldOut)
def update_field_monitoring(
    field_id: int,
    monitoring_data: schemas.FieldMonitoringUpdate,
    db: Session = Depends(get_db),
    current_user: schemas.UserOut = Depends(get_current_user)
):
    """Включает или выключает автономный мониторинг для поля."""
    field = crud.get_field_by_id(db, field_id)
    if not field:
        raise HTTPException(status_code=404, detail="Field not found")
    if field.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to update this field")
    
    # crud.update_field универсален и может принять новую схему
    updated_field = crud.update_field(db=db, field_id=field_id, field_data=monitoring_data)
    if not updated_field:
        raise HTTPException(status_code=404, detail="Field not found while updating")
    return updated_field
# --- КОНЕЦ ДОБАВЛЕННОГО БЛОКА ---

@router.delete("/{field_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_field_by_id(
    field_id: int,
    db: Session = Depends(get_db),
    current_user: schemas.UserOut = Depends(get_current_user)
):
    """Удаляет поле по ID."""
    field = crud.get_field_by_id(db, field_id)
    if not field:
        raise HTTPException(status_code=404, detail="Field not found")

    if field.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to delete this field")

    crud.delete_field(db=db, field_id=field_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)