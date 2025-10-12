import os
from fastapi import FastAPI, APIRouter
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

import models
from database import engine
from auth import router as auth_router # <--- ИМПОРТ РОУТЕРА
from analysis import router as analysis_router # <--- ИМПОРТ НОВОГО РОУТЕРА

# **Важное замечание:** Мы НЕ используем Alembic для миграций в этом проекте.
# Следующая строка кода отвечает за создание всех таблиц на основе моделей SQLAlchemy
# при каждом запуске приложения. Это подходит для разработки и простых сценариев.
models.Base.metadata.create_all(bind=engine)

load_dotenv()

app = FastAPI(
    title="Plotix-Agro API",
    version="1.0.0"
)

# Настройка CORS
origins = [
    os.getenv("CORS_ORIGIN", "http://localhost:5173"), # Добавлено значение по умолчанию
]

api_router = APIRouter(prefix="/api/v1")

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Подключение роутеров ---
app.include_router(auth_router) # <--- ПОДКЛЮЧЕНИЕ РОУТЕРА АУТЕНТИФИКАЦИИ
app.include_router(analysis_router) # <--- ПОДКЛЮЧЕНИЕ РОУТЕРА АНАЛИЗА

app.include_router(api_router)

@app.get("/")
def read_root():
    return {"message": "Welcome to Plotix-Agro Backend"}