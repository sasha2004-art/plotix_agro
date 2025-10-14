import json
from pydantic import BaseModel, EmailStr, ConfigDict, validator
from typing import Dict, Any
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
    
    # БЫЛО: class Config: orm_mode = True
    model_config = ConfigDict(from_attributes=True) # СТАЛО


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

    @validator('geometry', pre=True)
    def parse_geometry(cls, v):
        if isinstance(v, str):
            return json.loads(v)
        return v

    # БЫЛО: class Config: orm_mode = True
    model_config = ConfigDict(from_attributes=True) # СТАЛО
    
class AnalysisRequestResponse(BaseModel):
    message: str
    task_id: UUID # Возвращаем UUID задачи