from pydantic import BaseModel, EmailStr, constr
from typing import Optional, Literal

from app.core.enums import UserRole


class UserBase(BaseModel):
    email: EmailStr
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    role: Literal[UserRole.CUSTOMER.value, UserRole.CONTRACTOR.value]


class UserCreate(UserBase):
    password: constr(min_length=8, max_length=72)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserOut(UserBase):
    id: int

    model_config = {"from_attributes": True}
