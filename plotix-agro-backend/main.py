from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware
from config import settings
# Импортируем engine и Base для создания таблиц
from database import engine, Base 
# Импортируем модели, чтобы Base.metadata их 'увидела'
from models import user

# Функция для создания таблиц в БД, если их нет
def create_db_tables():
    # Создает все таблицы, унаследованные от Base. 
    # Если таблица уже существует, она игнорируется.
    Base.metadata.create_all(bind=engine)

# Вызываем функцию создания таблиц до инициализации FastAPI. 
# Это заменяет Alembic для первичного создания БД.
create_db_tables()

# Инициализация FastAPI app
app = FastAPI(title="Plotix-Agro Backend", version="1.0.0")

# Настройка CORS middleware 
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.CORS_ORIGIN],
    allow_credentials=True,
    allow_methods=["*"], 
    allow_headers=["*"], 
)

# Простой эндпоинт для проверки работоспособности
@app.get("/")
def read_root():
    return {"message": "Plotix-Agro Backend is running!"}