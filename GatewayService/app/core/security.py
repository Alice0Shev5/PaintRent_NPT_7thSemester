from datetime import datetime, timedelta, timezone
from jose import jwt
from pwdlib import PasswordHash
from app.settings import settings

from uuid import UUID

ALGORITHM = "HS256"


def decode_token(token: str) -> dict:
    """Расшифровывает токен. Если подпись неверна или время вышло — выбросит ошибку."""
    return jwt.decode(token, settings.SECRET_KEY, algorithms=[ALGORITHM])


def user_id_from_payload(payload: dict) -> UUID:
    """Извлекает UUID пользователя из claim 'sub'."""
    sub = payload.get("sub")
    if not sub:
        raise ValueError("Token has no 'sub'")
    return UUID(sub)

def role_from_payload(payload: dict) -> str:
    """Извлекает роль из claim 'role'."""
    role = payload.get("role")
    if not role:
        raise ValueError("Token has no 'role'")
    return role