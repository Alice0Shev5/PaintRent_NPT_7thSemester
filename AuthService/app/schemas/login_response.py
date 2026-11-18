from pydantic import BaseModel
from uuid import UUID

class TokensPair(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user_id: UUID | None = None