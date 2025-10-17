# backend/models.py

import uuid
# 1. Импортируем Boolean
from sqlalchemy import Column, Integer, String, DateTime, Float, Text, JSON, ForeignKey, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship 
from sqlalchemy.sql import func

from database import Base 

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    full_name = Column(String(100), nullable=False)
    hashed_password = Column(String, nullable=False)
    created_at = Column(DateTime, server_default=func.now())

    fields = relationship("Field", back_populates="owner")

class Field(Base):
    __tablename__ = "fields"

    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String(100), nullable=False)
    crop = Column(String(80), nullable=True)
    geometry = Column(Text, nullable=False)
    area_hectares = Column(Float, nullable=False)
    created_at = Column(DateTime, server_default=func.now())
    
    # 2. Добавляем новые колонки согласно AGENTS.md и дизайну
    monitoring_enabled = Column(Boolean, default=False, nullable=False)
    last_health_status = Column(String, nullable=True)
    last_analysis_at = Column(DateTime, nullable=True) # <-- ДОБАВЛЕНО


    owner = relationship("User", back_populates="fields")
    analysis_results = relationship(
        "AnalysisResult",
        back_populates="field",
        cascade="all, delete-orphan"
    )

class AnalysisResult(Base):
    __tablename__ = "analysis_results"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    field_id = Column(Integer, ForeignKey("fields.id"), nullable=False)
    task_id = Column(String, unique=True, nullable=True)
    status = Column(String, nullable=False, default='PENDING')
    analysis_type = Column(String, nullable=False)
    result_data = Column(JSON, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    completed_at = Column(DateTime, nullable=True)

    field = relationship("Field", back_populates="analysis_results")

# --- НОВЫЙ БЛОК: МОДЕЛЬ ДЛЯ АГРОХИМИКАТОВ ---
class AgriculturalProduct(Base):
    __tablename__ = "agricultural_products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    solves_problem = Column(String(100), index=True, nullable=False)
    avg_cost_per_hectare = Column(Float, nullable=False)
    application_method = Column(Text, nullable=True)
    description = Column(Text, nullable=True)

    def to_dict(self):
        """Сериализует объект в словарь для передачи в LLM."""
        return {
            "name": self.name,
            "solves_problem": self.solves_problem,
            "avg_cost_per_hectare": self.avg_cost_per_hectare,
            "application_method": self.application_method,
            "description": self.description,
        }
# --- КОНЕЦ НОВОГО БЛОКА ---