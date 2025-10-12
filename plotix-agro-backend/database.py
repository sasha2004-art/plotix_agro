from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from config import settings

# Инициализация Engine с использованием DATABASE_URL из настроек
# `echo=True` можно использовать для отладки SQL-запросов
engine = create_engine(settings.DATABASE_URL)

# Настройка сессии. Каждый запрос к БД будет использовать экземпляр SessionLocal.
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Базовый класс для всех моделей SQLAlchemy
class Base(DeclarativeBase):
    pass

# Dependency для FastAPI: предоставляет сессию БД в эндпоинты
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()