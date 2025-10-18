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
                # --- Для LOW_NDVI (Азот и общий рост) ---
                models.AgriculturalProduct(
                    name="Аммиачная селитра",
                    solves_problem="LOW_NDVI",
                    avg_cost_per_hectare=3500.0,
                    application_method="Внесение с помощью разбрасывателя удобрений перед посевом или в качестве подкормки.",
                    description="Высокоэффективное азотное удобрение для стимулирования роста вегетативной массы."
                ),
                models.AgriculturalProduct(
                    name="Карбамид (мочевина)",
                    solves_problem="LOW_NDVI",
                    avg_cost_per_hectare=2800.0,
                    application_method="Внекорневая подкормка (опрыскивание) или внесение в почву.",
                    description="Концентрированное азотное удобрение для быстрого восполнения дефицита азота."
                ),
                models.AgriculturalProduct(
                    name="NPK-удобрение (16:16:16)",
                    solves_problem="LOW_NDVI",
                    avg_cost_per_hectare=5500.0,
                    application_method="Вносится при основной обработке почвы или припосевное внесение.",
                    description="Комплексное удобрение, обеспечивающее сбалансированное питание на всех этапах роста."
                ),
                # --- Для DROUGHT_STRESS (низкий NDWI) ---
                models.AgriculturalProduct(
                    name="Гумат калия (антистрессант)",
                    solves_problem="DROUGHT_STRESS",
                    avg_cost_per_hectare=1800.0,
                    application_method="Внекорневая обработка совместно с поливом для повышения стрессоустойчивости.",
                    description="Стимулятор роста и антистрессант, повышает засухоустойчивость и улучшает структуру почвы."
                ),
                models.AgriculturalProduct(
                    name="Суперабсорбирующий полимер (гидрогель)",
                    solves_problem="DROUGHT_STRESS",
                    avg_cost_per_hectare=7000.0,
                    application_method="Внесение в почву перед посадкой для удержания влаги в корневой зоне.",
                    description="Способен впитывать и удерживать большие объемы воды, постепенно отдавая ее растениям."
                ),
                # --- Для FIELD_VARIABILITY (высокая неоднородность) ---
                models.AgriculturalProduct(
                    name="Дифференцированное внесение NPK",
                    solves_problem="FIELD_VARIABILITY",
                    avg_cost_per_hectare=6000.0,
                    application_method="Требует карты предписаний и техники с GPS. Удобрения вносятся разными дозами на разные участки поля.",
                    description="Выравнивает неоднородность поля, оптимизируя питание и экономя ресурсы. Стоимость включает анализ и создание карты."
                ),
                models.AgriculturalProduct(
                    name="Детальный агрохимический анализ почвы",
                    solves_problem="FIELD_VARIABILITY",
                    avg_cost_per_hectare=1500.0,
                    application_method="Отбор проб почвы по сетке для выявления причин неоднородности.",
                    description="Первоочередная мера для понимания причин вариабельности. Не является химикатом, а услугой."
                ),
                # --- Для WATERLOGGING (переувлажнение) ---
                models.AgriculturalProduct(
                    name="Аэрация почвы (щелевание)",
                    solves_problem="WATERLOGGING",
                    avg_cost_per_hectare=2500.0,
                    application_method="Механическая обработка почвы для улучшения ее воздухо- и водопроницаемости.",
                    description="Разрушает уплотненный слой почвы (плужную подошву), улучшая дренаж и доступ воздуха к корням. Указана стоимость услуги."
                ),
                # --- Для PEST_STRESS (вредители/болезни) ---
                models.AgriculturalProduct(
                    name="Системный инсектицид широкого спектра",
                    solves_problem="PEST_STRESS",
                    avg_cost_per_hectare=2000.0,
                    application_method="Опрыскивание посевов при обнаружении вредителей или для профилактики.",
                    description="Защищает растение от широкого круга сосущих и грызущих вредителей."
                ),
                models.AgriculturalProduct(
                    name="Контактно-системный фунгицид",
                    solves_problem="PEST_STRESS",
                    avg_cost_per_hectare=2300.0,
                    application_method="Профилактическое или лечебное опрыскивание для борьбы с грибковыми заболеваниями.",
                    description="Предотвращает развитие болезней (ржавчина, септориоз, мучнистая роса), которые ослабляют растения."
                ),
                # --- Для дефицита калия ---
                models.AgriculturalProduct(
                    name="Калийная селитра",
                    solves_problem="POTASSIUM_DEFICIENCY",
                    avg_cost_per_hectare=4500.0,
                    application_method="Фертигация (внесение с поливной водой) или внекорневая подкормка в период формирования плодов.",
                    description="Комплексное удобрение, обеспечивающее растения калием и азотом, улучшает качество плодов."
                ),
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
        # --- ИЗМЕНЕНИЕ ЗДЕСЬ ---
        # Теперь цикл не пересылает сообщение, а просто ждет, 
        # чтобы соединение оставалось открытым. 
        # Логика отправки будет в другом месте.
        while True:
            # Ожидаем сообщение от клиента (например, от пульта)
            data = await websocket.receive_text()
            # Получив сообщение, транслируем его всем остальным клиентам этого пользователя
            await manager.broadcast_to_user_peers(user.id, data, sender=websocket)
        # --- КОНЕЦ ИЗМЕНЕНИЙ ---
    except WebSocketDisconnect:
        manager.disconnect(user.id, websocket)


@app.get("/")
def read_root():
    return {"message": "Welcome to Plotix-Agro Backend"}