import json
from datetime import datetime
from pydantic import BaseModel, EmailStr, ConfigDict, validator
# 1. Импортируем Optional
from typing import Dict, Any, Optional
from uuid import UUID

# ================= USER SCHEMAS =================
class UserCreate(BaseModel):
    full_name: str
    email: EmailStr
    password: str

class UserOut(BaseModel):
    id: int
    full_name: str
    email: EmailStr
    
    model_config = ConfigDict(from_attributes=True)


# ================= TOKEN SCHEMAS =================
class Token(BaseModel):
    access_token: str
    token_type: str

# ================= FIELD SCHEMAS =================
class FieldCreate(BaseModel):
    name: str
    geometry: Dict[str, Any]

class FieldOut(BaseModel):
    id: int
    owner_id: int
    name: str
    geometry: Dict[str, Any]
    area_hectares: float
    # 2. Добавляем новое поле
    last_health_status: Optional[str] = None
    last_analysis_at: Optional[datetime] = None # <--- ДОБАВЬТЕ ЭТУ СТРОКУ

    @validator('geometry', pre=True)
    def parse_geometry(cls, v):
        if isinstance(v, str):
            return json.loads(v)
        return v

    model_config = ConfigDict(from_attributes=True)
    
class AnalysisRequestResponse(BaseModel):
    message: strф# backend/schemas.py

# ... другие импорты
from typing import Dict, Any, Optional
from datetime import datetime # Убедитесь, что datetime импортирован

# ...

class FieldOut(BaseModel):
    id: int
    owner_id: int
    name: str
    geometry: Dict[str, Any]
    area_hectares: float
    last_health_status: Optional[str] = None
    last_analysis_at: Optional[datetime] = None # <--- ДОБАВЬТЕ ЭТУ СТРОКУ

    @validator('geometry', pre=True)
    def parse_geometry(cls, v):
        if isinstance(v, str):
            return json.loads(v)
        return v

    model_config = ConfigDict(from_attributes=True)

# ... остальная часть файла
    task_id: UUID

# ================= ANALYSIS SCHEMAS =================
class AnalysisResultOut(BaseModel):
    id: UUID
    field_id: int
    status: str
    analysis_type: str
    result_data: Dict[str, Any] | None
    created_at: datetime
    completed_at: datetime | None

    model_config = ConfigDict(from_attributes=True)