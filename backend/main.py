import os
from fastapi import FastAPI, APIRouter
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

import models
from database import engine
from auth import router as auth_router
from analysis import router as analysis_router
from fields import router as fields_router # <-- Импортируем новый роутер

# Создание таблиц в БД
models.Base.metadata.create_all(bind=engine)

load_dotenv()

app = FastAPI(
    title="Plotix-Agro API",
    version="1.0.0"
)

# Настройка CORS
origins = [
    os.getenv("CORS_ORIGIN", "http://localhost:5173"),
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 1. Создаем главный роутер с префиксом /api/v1
api_router = APIRouter(prefix="/api/v1")

# 2. Включаем все роутеры ВНУТРЬ api_router
api_router.include_router(auth_router)
api_router.include_router(analysis_router)
api_router.include_router(fields_router) # <-- Добавляем роутер полей

# 3. Подключаем ТОЛЬКО главный роутер к основному приложению app
app.include_router(api_router)


# Этот эндпоинт останется в корне, по адресу "/"
@app.get("/")
def read_root():
    return {"message": "Welcome to Plotix-Agro Backend"}