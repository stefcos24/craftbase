from uuid import UUID

from pydantic import BaseModel, EmailStr


class ProfileBase(BaseModel):
    first_name: str | None = None
    last_name: str | None = None


class ProfileCreate(ProfileBase):
    pass


class ProfileUpdate(ProfileBase):
    pass


class ProfileOut(ProfileBase):
    id: UUID
    email: EmailStr
    role: str

    model_config = {"from_attributes": True}
