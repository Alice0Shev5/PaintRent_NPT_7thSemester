import asyncio
import json
import aio_pika
from fastapi import WebSocket
from typing import Dict, Set
import os
# Хранилище активных WebSocket-соединений: user_id -> set of websockets
active_connections: Dict[str, Set[WebSocket]] = {}

RABBIT_HOST = os.getenv("RABBITMQ_HOST", "localhost")
RABBIT_PORT = os.getenv("RABBITMQ_PORT", "5672")
RABBIT_USER = os.getenv("RABBITMQ_USER", "guest")
RABBIT_PASS = os.getenv("RABBITMQ_PASS", "guest")
RABBIT_URL = f"amqp://{RABBIT_USER}:{RABBIT_PASS}@{RABBIT_HOST}:{RABBIT_PORT}/"
QUEUE_NAME = "notifications"


async def register_ws(user_id: str, websocket: WebSocket):
    await websocket.accept()
    active_connections.setdefault(user_id, set()).add(websocket)


def unregister_ws(user_id: str, websocket: WebSocket):
    if user_id in active_connections:
        active_connections[user_id].discard(websocket)
        if not active_connections[user_id]:
            del active_connections[user_id]


async def send_to_user(user_id: str, message: str):
    """Отправляем уведомление всем сокетам пользователя"""
    if user_id not in active_connections:
        print(f"[NotificationService] Пользователь {user_id} не в сети. Сообщение: {message}")
        return
    for ws in list(active_connections[user_id]):
        try:
            await ws.send_text(message)
            print(f"[NotificationService] Отправлено {user_id}: {message}")
        except Exception as e:
            print(f"Ошибка отправки: {e}")
            unregister_ws(user_id, ws)


async def consume_rabbit():
    """Фоновая задача: слушает очередь RabbitMQ и рассылаем по WebSocket"""
    connection = await aio_pika.connect_robust(RABBIT_URL)
    channel = await connection.channel()

    queue = await channel.declare_queue(QUEUE_NAME, durable=True)

    print("[NotificationService] Подписались на очередь", QUEUE_NAME)

    async with queue.iterator() as queue_iter:  # Basic.Consume
        async for message in queue_iter:
            async with message.process():  # At-least-once
                try:
                    data = json.loads(message.body.decode())
                    user_id = str(data["user_id"])
                    text = data["message"]
                    await send_to_user(user_id, text)
                except Exception as e:
                    print(f"[NotificationService] Ошибка обработки сообщения: {e}")