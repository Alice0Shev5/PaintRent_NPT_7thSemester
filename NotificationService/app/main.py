from contextlib import asynccontextmanager
import asyncio
from fastapi import FastAPI, WebSocket, WebSocketDisconnect

from app.rabbit_consumer import consume_rabbit, register_ws, unregister_ws


@asynccontextmanager
async def lifespan(app: FastAPI):
    # запускаем фоновый потребитель RabbitMQ
    task = asyncio.create_task(consume_rabbit())
    yield
    task.cancel()


app = FastAPI(lifespan=lifespan, title="Notification Service")


@app.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: str):
    await register_ws(user_id, websocket)
    try:
        while True:
            # держим соединение, можно читать ping/pong
            await websocket.receive_text()
    except WebSocketDisconnect:
        unregister_ws(user_id, websocket)
        print(f"[NotificationService] {user_id} отключился")