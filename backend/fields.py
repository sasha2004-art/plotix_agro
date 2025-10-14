import json
from typing import List
from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session
from pyproj import Geod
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
        geod = Geod(ellps='WGS84')
        area_m2, _ = geod.geometry_area_perimeter(s)
        return abs(area_m2 / 10000.0)
    except Exception:
        return 0.0

@router.post("/", response_model=schemas.FieldOut, status_code=status.HTTP_201_CREATED)
def create_field(
    field_data: schemas.FieldCreate,
    db: Session = Depends(get_db),
    current_user: schemas.UserOut = Depends(get_current_user)
):
    geometry_str = json.dumps(field_data.geometry)
    area = calculate_area_hectares(field_data.geometry)
    if area == 0.0:
        raise HTTPException(status_code=400, detail="Invalid geometry for area calculation")
    created_field = crud.create_field(db=db, owner_id=current_user.id, name=field_data.name, geometry=geometry_str, area_hectares=area)
    return created_field

@router.get("/", response_model=List[schemas.FieldOut])
def read_user_fields(
    db: Session = Depends(get_db),
    current_user: schemas.UserOut = Depends(get_current_user)
):
    fields = crud.get_fields_by_owner(db, owner_id=current_user.id)
    return fields

@router.put("/{field_id}", response_model=schemas.FieldOut)
def update_user_field(
    field_id: int,
    field_data: schemas.FieldCreate,
    db: Session = Depends(get_db),
    current_user: schemas.UserOut = Depends(get_current_user)
):
    """Обновляет поле пользователя."""
    field = crud.get_field_by_id(db, field_id)
    if not field:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Field not found")
    if field.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to update this field")
    
    geometry_str = json.dumps(field_data.geometry)
    area = calculate_area_hectares(field_data.geometry)
    if area == 0.0:
        raise HTTPException(status_code=400, detail="Invalid geometry for area calculation")
        
    updated_field = crud.update_field(db, field, name=field_data.name, geometry=geometry_str, area_hectares=area)
    return updated_field

@router.delete("/{field_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user_field(
    field_id: int,
    db: Session = Depends(get_db),
    current_user: schemas.UserOut = Depends(get_current_user)
):
    """Удаляет поле пользователя."""
    field = crud.get_field_by_id(db, field_id)
    if not field:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Field not found")
    if field.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to delete this field")
        
    crud.delete_field(db, field)
    return Response(status_code=status.HTTP_204_NO_CONTENT)