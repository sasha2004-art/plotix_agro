import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

# ИЗМЕНЕНО: убрали точки перед импортами
from database import engine 
import models

# Явное указание, что мы НЕ используем Alembic.
# Вместо этого, следующая строка кода создает таблицы при запуске приложения,
# если они еще не существуют в базе данных.
models.Base.metadata.create_all(bind=engine)

load_dotenv()

app = FastAPI(
    title="Plotix-Agro API",
    version="1.0.0"
)

# Настройка CORS
origins = [
    os.getenv("CORS_ORIGIN"),
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"message": "Welcome to Plotix-Agro Backend"}