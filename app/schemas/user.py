from uuid import UUID

from pydantic import BaseModel, EmailStr, constr
from typing import Literal

from app.core.enums import UserRole


class UserBase(BaseModel):
    email: EmailStr
    first_name: str | None = None
    last_name: str | None = None
    role: Literal[UserRole.CUSTOMER.value, UserRole.CONTRACTOR.value]


class UserCreate(UserBase):
    password: constr(min_length=8, max_length=72)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserOut(UserBase):
    id: UUID

    model_config = {"from_attributes": True}
