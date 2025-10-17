# backend/websocket_manager.py

from fastapi import WebSocket
from typing import Dict, List

class ConnectionManager:
    def __init__(self):
        # Словарь для хранения активных соединений: {user_id: [WebSocket, WebSocket, ...]}
        self.active_connections: Dict[int, List[WebSocket]] = {}

    async def connect(self, user_id: int, websocket: WebSocket):
        await websocket.accept()
        if user_id not in self.active_connections:
            self.active_connections[user_id] = []
        self.active_connections[user_id].append(websocket)
        print(f"User {user_id} connected. Total connections for user: {len(self.active_connections[user_id])}")


    def disconnect(self, user_id: int, websocket: WebSocket):
        if user_id in self.active_connections:
            self.active_connections[user_id].remove(websocket)
            if not self.active_connections[user_id]:
                del self.active_connections[user_id]
            print(f"User {user_id} disconnected.")

    async def send_personal_message(self, message: str, user_id: int):
        if user_id in self.active_connections:
            for connection in self.active_connections[user_id]:
                await connection.send_text(message)

    # --- НОВЫЙ МЕТОД ---
    async def broadcast_to_user_peers(self, user_id: int, message: str, sender: WebSocket):
        """Отправляет сообщение всем клиентам пользователя, кроме отправителя."""
        if user_id in self.active_connections:
            for connection in self.active_connections[user_id]:
                if connection != sender:
                    await connection.send_text(message)

manager = ConnectionManager()