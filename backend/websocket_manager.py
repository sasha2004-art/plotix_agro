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
            try:
                self.active_connections[user_id].remove(websocket)
                remaining = len(self.active_connections[user_id])
                print(f"User {user_id} disconnected. {remaining} connections remaining.")
                if not self.active_connections[user_id]:
                    del self.active_connections[user_id]
                    print(f"Removed user {user_id} from active connections list.")
            except ValueError:
                # Эта ошибка может произойти, если disconnect вызывается для уже удаленного сокета.
                # Это безопасно и можно проигнорировать.
                pass

    async def send_personal_message(self, message: str, user_id: int):
        if user_id in self.active_connections:
            for connection in self.active_connections[user_id]:
                await connection.send_text(message)

    async def broadcast_to_user_peers(self, user_id: int, message: str, sender: WebSocket):
        """
        Отправляет сообщение всем клиентам пользователя, кроме отправителя.
        Эта версия более надежна и устойчива к "устаревшим" соединениям.
        """
        if user_id in self.active_connections:
            stale_connections = []
            # Итерируемся по копии списка, чтобы безопасно удалять элементы в процессе
            for connection in self.active_connections[user_id][:]:
                if connection == sender:
                    continue
                try:
                    await connection.send_text(message)
                except Exception as e:
                    # Если отправка не удалась, значит соединение "устарело".
                    # Добавляем его в список на удаление.
                    print(f"Could not send message to a client for user {user_id}: {e}")
                    stale_connections.append(connection)
            
            # Удаляем все "устаревшие" соединения
            if stale_connections:
                print(f"Cleaning up {len(stale_connections)} stale connections for user {user_id}.")
                for connection in stale_connections:
                    self.disconnect(user_id, connection)

manager = ConnectionManager()