import uuid
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_current_user_id, get_current_role, get_db
from app.db.model import User, ClientProfile, PartnerProfile, UserRole
from app.schemas.user import UserUpdate, UserRead

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=UserRead)
async def get_me(user: User = Depends(get_current_user)):
    """Профиль уже заполнен (иначе get_current_user вернёт 401/404)."""
    return user


@router.patch("/me", response_model=UserRead, status_code=status.HTTP_200_OK)
async def upsert_my_profile(
    payload: UserUpdate,
    user_id: uuid.UUID = Depends(get_current_user_id),   # ← БЕЗ похода в БД
    role: UserRole = Depends(get_current_role),          # ← из токена
    db: AsyncSession = Depends(get_db),
):
    """
    Идемпотентный upsert профиля:
      - профиля нет → создаём с id из AuthService (claim 'sub' в JWT);
      - профиль есть → обновляем бизнес-поля.
    Конфиденциальные данные (email, password) сюда не попадают.
    """
    user = await db.get(User, user_id)

    if user is None:
        user = User(
            id=user_id,
            role=role,
            name=payload.name,
            surname=payload.surname,
            is_profile_completed=True,
        )
        db.add(user)
        await db.flush()

        if role == UserRole.CLIENT:
            db.add(ClientProfile(user_id=user_id, phone=payload.phone))
        elif role == UserRole.PARTNER:
            db.add(PartnerProfile(
                user_id=user_id,
                phone=payload.phone,
                company_name=payload.company_name,
                address=payload.address,
            ))
    else:
        user.name = payload.name
        user.surname = payload.surname
        user.is_profile_completed = True

        if role == UserRole.CLIENT and user.client_profile:
            user.client_profile.phone = payload.phone or user.client_profile.phone
        if role == UserRole.PARTNER and user.partner_profile:
            p = user.partner_profile
            p.phone = payload.phone or p.phone
            p.company_name = payload.company_name or p.company_name
            p.address = payload.address or p.address

    await db.commit()
    await db.refresh(user)
    return user