import json
from pydantic import BaseModel, EmailStr, validator
from typing import Dict, Any

# ================= USER SCHEMAS =================
class UserCreate(BaseModel):
    full_name: str
    email: EmailStr
    password: str

class UserOut(BaseModel):
    id: int
    full_name: str
    email: EmailStr

    class Config:
        orm_mode = True

# ================= TOKEN SCHEMAS =================
class Token(BaseModel):
    access_token: str
    token_type: str

# ================= FIELD SCHEMAS =================
class FieldCreate(BaseModel):
    name: str
    geometry: Dict[str, Any] # Ожидаем GeoJSON-совместимый объект

class FieldOut(BaseModel):
    id: int
    owner_id: int
    name: str
    geometry: Dict[str, Any] # Будем отдавать объект, а не строку
    area_hectares: float

    @validator('geometry', pre=True)
    def parse_geometry(cls, v):
        if isinstance(v, str):
            return json.loads(v)
        return v

    class Config:
        orm_mode = True