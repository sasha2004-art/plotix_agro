import os
from fastapi import FastAPI, APIRouter, WebSocket, WebSocketDisconnect, Depends
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import json

import models
import schemas
import crud
from database import engine, SessionLocal
from auth import router as auth_router, get_current_user_ws
from analysis import router as analysis_router
from fields import router as fields_router
from users import router as users_router
from websocket_manager import manager

# --- НОВЫЙ БЛОК: Функция для наполнения БД ---
def seed_database():
    db = SessionLocal()
    try:
        # Проверяем, есть ли уже продукты в таблице
        if crud.get_product_count(db) == 0:
            print("Database is empty. Seeding initial agricultural products...")
            products_to_add = [
                models.AgriculturalProduct(
                    name="Аммиачная селитра",
                    solves_problem="LOW_NDVI",
                    avg_cost_per_hectare=3000.0,
                    application_method="Внесение с помощью разбрасывателя удобрений перед посевом или в качестве подкормки.",
                    description="Высокоэффективное азотное удобрение для стимулирования роста вегетативной массы."
                ),
                models.AgriculturalProduct(
                    name="Карбамид (мочевина)",
                    solves_problem="LOW_NDVI",
                    avg_cost_per_hectare=2500.0,
                    application_method="Внекорневая подкормка (опрыскивание) или внесение в почву.",
                    description="Концентрированное азотное удобрение для быстрого восполнения дефицита азота."
                ),
                models.AgriculturalProduct(
                    name="Гумат калия",
                    solves_problem="DROUGHT_STRESS",
                    avg_cost_per_hectare=1500.0,
                    application_method="Внекорневая обработка совместно с поливом для повышения стрессоустойчивости.",
                    description="Стимулятор роста и антистрессант, повышает засухоустойчивость растений и улучшает структуру почвы."
                ),
                models.AgriculturalProduct(
                    name="Калийная селитра",
                    solves_problem="POTASSIUM_DEFICIENCY",
                    avg_cost_per_hectare=4500.0,
                    application_method="Фертигация (внесение с поливной водой) или внекорневая подкормка в период формирования плодов.",
                    description="Комплексное удобрение, обеспечивающее растения калием и азотом, улучшает качество плодов."
                ),
                models.AgriculturalProduct(
                    name="Сульфат магния",
                    solves_problem="LOW_NDVI",
                    avg_cost_per_hectare=1800.0,
                    application_method="Внекорневая подкормка для быстрого устранения дефицита магния.",
                    description="Источник магния и серы, ключевых элементов для фотосинтеза и формирования хлорофилла."
                )
            ]
            db.add_all(products_to_add)
            db.commit()
            print("Seeding complete.")
        else:
            print("Agricultural products table is not empty. Skipping seeding.")
    finally:
        db.close()

# --- КОНЕЦ НОВОГО БЛОКА ---

models.Base.metadata.create_all(bind=engine)
seed_database() # <-- ВЫЗЫВАЕМ ФУНКЦИЮ ПОСЛЕ СОЗДАНИЯ ТАБЛИЦ

load_dotenv()
app = FastAPI(title="Plotix-Agro API", version="1.0.0")
origins = [os.getenv("CORS_ORIGIN", "http://localhost:5173")]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(auth_router)
api_router.include_router(analysis_router)
api_router.include_router(fields_router)
api_router.include_router(users_router)
app.include_router(api_router)

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket, user: schemas.UserOut = Depends(get_current_user_ws)):
    if not user:
        await websocket.close(code=1008)
        return
        
    await manager.connect(user.id, websocket)
    try:
        # --- БЛОК ИЗМЕНЕН ---
        # Теперь мы не просто ждем, а слушаем, обрабатываем и пересылаем сообщения.
        while True:
            data = await websocket.receive_text()
            # Просто пересылаем полученное сообщение другим клиентам этого же пользователя
            await manager.broadcast_to_user_peers(user.id, data, sender=websocket)
        # --- КОНЕЦ ИЗМЕНЕНИЙ ---
    except WebSocketDisconnect:
        manager.disconnect(user.id, websocket)


@app.get("/")
def read_root():
    return {"message": "Welcome to Plotix-Agro Backend"}