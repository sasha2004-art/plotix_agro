# backend/models.py

import uuid
from sqlalchemy import Column, Integer, String, DateTime, Float, Text, JSON, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func

from database import Base 

class User(Base):
    # ... без изменений
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    full_name = Column(String(100), nullable=False)
    hashed_password = Column(String, nullable=False)
    created_at = Column(DateTime, server_default=func.now())

class Field(Base):
    # ... без изменений
    __tablename__ = "fields"

    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String(100), nullable=False)
    geometry = Column(Text, nullable=False)
    area_hectares = Column(Float, nullable=False)
    created_at = Column(DateTime, server_default=func.now())

class AnalysisResult(Base):
    __tablename__ = "analysis_results"

    # Используем UUID как первичный ключ, как указано в AGENTS.md
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    field_id = Column(Integer, ForeignKey("fields.id"), nullable=False)
    task_id = Column(String, unique=True, nullable=True) # ID задачи из Celery
    status = Column(String, nullable=False, default='PENDING')
    analysis_type = Column(String, nullable=False)
    result_data = Column(JSON, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    completed_at = Column(DateTime, nullable=True)