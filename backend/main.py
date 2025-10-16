import os
from fastapi import FastAPI, APIRouter, WebSocket, WebSocketDisconnect, Depends
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

import models
import schemas
from database import engine
# 1. Импортируем НОВУЮ зависимость и новый роутер
from auth import router as auth_router, get_current_user_ws
from analysis import router as analysis_router
from fields import router as fields_router
from users import router as users_router # <-- ДОБАВЛЕНО
from websocket_manager import manager 

models.Base.metadata.create_all(bind=engine)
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
api_router.include_router(users_router) # <-- ДОБАВЛЕНО
app.include_router(api_router)

@app.websocket("/ws")
# 2. Используем get_current_user_ws вместо get_current_user
async def websocket_endpoint(websocket: WebSocket, user: schemas.UserOut = Depends(get_current_user_ws)):
    """
    Этот эндпоинт обрабатывает WebSocket соединения.
    Фронтенд должен передать токен в query-параметре, например:
    ws://.../ws?token=...
    """
    if not user:
        await websocket.close(code=1008)
        return
        
    await manager.connect(user.id, websocket)
    try:
        while True:
            # Просто держим соединение открытым
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(user.id, websocket)


@app.get("/")
def read_root():
    return {"message": "Welcome to Plotix-Agro Backend"}