from sqlalchemy import Column, Integer, String, DateTime, Float, Text, JSON, ForeignKey
from sqlalchemy.sql import func

# ИЗМЕНЕНО: убрали точку перед импортом
from database import Base 

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    full_name = Column(String(100), nullable=False)
    hashed_password = Column(String, nullable=False)
    created_at = Column(DateTime, server_default=func.now())

class Field(Base):
    __tablename__ = "fields"

    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String(100), nullable=False)
    geometry = Column(Text, nullable=False)  # Для PostGIS используем Text, в продакшене GEOMETRY
    area_hectares = Column(Float, nullable=False)
    created_at = Column(DateTime, server_default=func.now())

class AnalysisResult(Base):
    __tablename__ = "analysis_results"

    id = Column(String, primary_key=True)  # UUID as string
    field_id = Column(Integer, ForeignKey("fields.id"), nullable=False)
    task_id = Column(String, unique=True, nullable=True)
    status = Column(String, nullable=False)  # PENDING, PROCESSING, SUCCESS, FAILED
    analysis_type = Column(String, nullable=False)  # FAST or DETAILED
    result_data = Column(JSON, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    completed_at = Column(DateTime, nullable=True)