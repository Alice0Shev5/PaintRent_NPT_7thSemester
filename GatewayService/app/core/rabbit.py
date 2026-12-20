import json
import aio_pika
from app.settings import settings  # или укажите URL напрямую

import os
RABBIT_HOST = os.getenv("RABBITMQ_HOST", "localhost")
RABBIT_PORT = os.getenv("RABBITMQ_PORT", "5672")
RABBIT_USER = os.getenv("RABBITMQ_USER", "guest")
RABBIT_PASS = os.getenv("RABBITMQ_PASS", "guest")
RABBIT_URL = f"amqp://{RABBIT_USER}:{RABBIT_PASS}@{RABBIT_HOST}:{RABBIT_PORT}/"
QUEUE_NAME = "notifications"

_connection = None
_channel = None


async def get_channel():
    global _connection, _channel
    if _connection is None or _connection.is_closed:
        _connection = await aio_pika.connect_robust(RABBIT_URL)
        _channel = await _connection.channel()
        await _channel.declare_queue(QUEUE_NAME, durable=True)
    return _channel


async def publish_notification(user_id: str, message: str):
    channel = await get_channel()
    payload = json.dumps({
        "user_id": str(user_id),
        "message": message,
    }).encode()
    await channel.default_exchange.publish(  # Direct Exchange
        aio_pika.Message(body=payload),
        routing_key=QUEUE_NAME,
    )
    print(f"[Gateway] Опубликовано уведомление для {user_id}: {message}")