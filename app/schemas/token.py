from pydantic import BaseModel

from app.schemas.user import UserOut


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    user: UserOut


class TokenData(BaseModel):
    user_id: str
    role: str | None = None