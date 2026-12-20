import asyncio
import sys
import websockets


async def listen(user_id: str):
    uri = f"ws://localhost:8002/ws/{user_id}"
    async with websockets.connect(uri) as ws:
        print(f"[Client {user_id}] Подключились к {uri}")
        while True:
            msg = await ws.recv()
            print(f"[УВЕДОМЛЕНИЕ для {user_id}]: {msg}")


if __name__ == "__main__":
    uid = sys.argv[1] if len(sys.argv) > 1 else "test-user"
    asyncio.run(listen(uid))