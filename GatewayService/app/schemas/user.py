from typing import Optional

from pydantic import BaseModel, EmailStr, ConfigDict, Field  # @validator
from uuid import UUID
from app.db.model import UserRole

class UserCreate(BaseModel):
    """Что клиент присылает при регистрации."""
    email: EmailStr
    password: str
    name: str = Field(..., min_length=3, max_length=50)
    surname: str
    role: UserRole = UserRole.CLIENT

    # Дополнительные поля для профилей (опционально)
    phone: str | None = None  # Только для Client
    company_name: str | None = None  # Только для PARTNER
    address: str | None = None  # Только для PARTNER

class UserRead(BaseModel):
    """Что мы отдаем клиенту."""
    id: UUID
    name: str
    surname: str
    role: UserRole
    is_profile_completed: bool

    # Говорим Pydantic, что можно читать данные из ORM-объекта
    model_config = ConfigDict(from_attributes=True,
                              # Эта строчка говорит: "если поля нет в ORM-объекте, не падай, а ставь None"
                              populate_by_name=True
                              )


class UserUpdate(BaseModel):
    """Дозаполнение/обновление профиля — только бизнес-поля."""
    name: str = Field(..., min_length=1, max_length=100)
    surname: str = Field(..., min_length=1, max_length=100)
    phone: Optional[str] = Field(None, max_length=20)
    company_name: Optional[str] = Field(None, max_length=255)   # PARTNER
    address: Optional[str] = Field(None, max_length=255)        # PARTNER