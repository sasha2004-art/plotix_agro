import json
from datetime import datetime
from pydantic import BaseModel, EmailStr, ConfigDict, validator, field_validator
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
    crop: str

    @field_validator("crop")
    @classmethod
    def crop_must_not_be_blank(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Crop must not be empty")
        return cleaned

class FieldOut(BaseModel):
    id: int
    owner_id: int
    name: str
    crop: Optional[str] = None
    geometry: Dict[str, Any]
    area_hectares: float
    last_health_status: Optional[str] = None
    last_analysis_at: Optional[datetime] = None
    monitoring_enabled: bool # <-- ДОБАВЛЕНО ПОЛЕ

    @field_validator('geometry', mode='before')
    @classmethod
    def parse_geometry(cls, v):
        if isinstance(v, str):
            return json.loads(v)
        return v

    model_config = ConfigDict(from_attributes=True)


class FieldUpdate(BaseModel):
    name: Optional[str] = None
    crop: Optional[str] = None
    
class FieldMonitoringUpdate(BaseModel):
    monitoring_enabled: bool
# --- КОНЕЦ ДОБАВЛЕННОГО БЛОКА ---

class AnalysisRequestResponse(BaseModel):
    message: str
    task_id: UUID

# ================= ANALYSIS SCHEMAS =================
class AnalysisResultOut(BaseModel):
    id: UUID
    field_id: int
    status: str
    analysis_type: str
    result_data: Optional[Dict[str, Any]] = None
    created_at: datetime
    completed_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)