import pytest
from sqlalchemy.future import select
from app.schemas.user import UserCreate
from app.services.user_service import UserService
from app.models.user import User


@pytest.mark.asyncio
class TestUserService:
    async def test_register_user(self, db_session):
        user_in = UserCreate(
            email="serviceclass@test.com",
            password="password123",
            first_name="Service",
            last_name="Class User",
            role="customer",
        )

        result = await UserService.register_user(user_in, db_session)
        user = result["user"]

        assert user.id is not None
        assert user.email == "serviceclass@test.com"

        res = await db_session.execute(select(User).where(User.email == user.email))
        db_user = res.scalar_one()
        assert db_user.email == user.email

    async def test_register_duplicate_user(self, db_session):
        user_in = UserCreate(
            email="dupservice@test.com",
            password="password123",
            first_name="Dup",
            last_name="Service",
            role="contractor",
        )

        await UserService.register_user(user_in, db_session)

        with pytest.raises(Exception):
            await UserService.register_user(user_in, db_session)