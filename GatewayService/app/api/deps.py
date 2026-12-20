from typing import AsyncGenerator, Callable, Awaitable
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession
from app.db.connection import AsyncSessionLocal
from fastapi import Depends, HTTPException, status
from app.core.security import decode_token
from app.db.crud.user import UserCRUD
from app.db.model import User, UserRole
from app.core.security import user_id_from_payload, role_from_payload
from app.clients.recommendation_client import RecommendationClient


from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

# БД
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Зависимость (Dependency) для получения сессии БД.
    FastAPI вызывает её перед каждым запросом.
    """
    async with AsyncSessionLocal() as session:
        try:
            # Отдаем сессию в эндпоинт (код после yield выполнится только после завершения эндпоинта)
            yield session
            # Если запрос прошел без ошибок — сохраняем изменения (коммит)
            await session.commit()
        except Exception:
            await session.rollback()
            raise

# JWT
bearer_scheme = HTTPBearer(auto_error=False)


async def get_token_payload(
        creds: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    ) -> dict:
    """Достает payload JWT без обращения к БД."""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    if creds is None:
        raise credentials_exception
    try:
        return decode_token(creds.credentials)
    except Exception:
        raise credentials_exception


async def get_current_user_id(
        payload: dict = Depends(get_token_payload),
    ) -> UUID:
    """UUID из токена"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        return user_id_from_payload(payload)
    except Exception:
        raise credentials_exception


async def get_current_role(
        payload: dict = Depends(get_token_payload),
) -> UserRole:
    """Роль из токена."""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        return UserRole(role_from_payload(payload))
    except Exception:
        raise credentials_exception


# Профиль (только для эндпоинтов, где он уже должен быть)
async def get_current_user(
        user_id: UUID = Depends(get_current_user_id),
        db: AsyncSession = Depends(get_db),
) -> User:
    """Возвращает ORM-объект User из Gateway."""
    user = await UserCRUD().get_by_id(db, user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Профиль не заполнен. Вызовите PATCH /gateway/api/v1/users/me",
        )
    return user

def require_role(*roles: UserRole):
    """Фабрика зависимостей: пропускает только пользователей с одной из указанных ролей."""
    async def _checker(
            current_user: User = Depends(get_current_user)
    ) -> User:
        if current_user.role not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You don't have permission to perform this action"
            )
        return current_user
    return _checker


async def get_recommendation_client():
    client = RecommendationClient()
    try:
        yield client
    finally:
        await client.close()


