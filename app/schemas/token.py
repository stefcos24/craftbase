from uuid import UUID

from pydantic import BaseModel

from app.schemas.user import UserOut


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    user: UserOut


class TokenData(BaseModel):
    user_id: UUID
    role: str | None = None