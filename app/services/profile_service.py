import uuid

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from sqlalchemy.exc import SQLAlchemyError

from app.schemas.profiles import ProfileUpdate
from app.models.user import User


class ProfileService:
    @staticmethod
    async def get_user_profile(db: AsyncSession, user_id: str):
        """Fetch the current user's profile."""
        result = await db.execute(select(User).where(User.id == user_id))
        return result.scalars().first()

    @staticmethod
    async def update_user_profile(db: AsyncSession, user_id: uuid.UUID, profile_data: ProfileUpdate):
        """Update the current user's profile details."""
        try:
            result = await db.execute(select(User).where(User.id == user_id))
            user = result.scalars().first()
            if not user:
                return None

            for key, value in profile_data.model_dump(exclude_unset=True).items():
                setattr(user, key, value)

            db.add(user)
            await db.commit()
            await db.refresh(user)
            return user

        except SQLAlchemyError:
            await db.rollback()
            raise

    @staticmethod
    async def get_all_users(db: AsyncSession):
        """Admin: get all users."""
        result = await db.execute(select(User))
        return result.scalars().all()

    @staticmethod
    async def update_other_user(db: AsyncSession, user_id: uuid.UUID, profile_data: ProfileUpdate):
        """Admin: update another user's profile."""
        return await ProfileService.update_user_profile(db, user_id, profile_data)
