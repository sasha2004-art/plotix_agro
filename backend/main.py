import os
from fastapi import FastAPI, APIRouter, WebSocket, WebSocketDisconnect, Depends
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import json # <-- Импортируем json

import models
import schemas
from database import engine
from auth import router as auth_router, get_current_user_ws
from analysis import router as analysis_router
from fields import router as fields_router
from users import router as users_router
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