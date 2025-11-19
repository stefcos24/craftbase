from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from fastapi import HTTPException, status
from datetime import datetime

from app.models.user import User
from app.schemas.user import UserCreate
from app.core.security import hash_password, create_access_token, \
    verify_password, create_refresh_token


class UserService:
    @staticmethod
    async def register_user(user_in: UserCreate, db: AsyncSession):
        result = await db.execute(
            select(User).where(User.email == user_in.email))
        existing = result.scalar_one_or_none()
        if existing:
            raise HTTPException(status_code=400,
                                detail="Email already registered")

        user = User(
            email=user_in.email,
            first_name=user_in.first_name,
            last_name=user_in.last_name,
            role=user_in.role,
            password=hash_password(user_in.password),
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)

        token = create_access_token({"sub": str(user.id)})
        return {"user": user, "token": token}

    @staticmethod
    async def login_user(email: str, password: str, db: AsyncSession):
        result = await db.execute(select(User).where(User.email == email))
        user = result.scalars().first()
        if not user or not verify_password(password, user.password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password",
            )
        if not user.is_active or user.is_deleted:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Account is deactivated or deleted",
            )

        access_token = create_access_token({"sub": str(user.id)})
        refresh_token = create_refresh_token({"sub": str(user.id)})

        return {
            "user": user,
            "access_token": access_token,
            "refresh_token": refresh_token,
        }

    @staticmethod
    async def deactivate_account(user_id: str, db: AsyncSession):
        """Deactivate user account"""
        result = await db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()

        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        if not user.is_active:
            raise HTTPException(status_code=400,
                                detail="Account already deactivated")

        user.is_active = False
        user.deactivated_at = datetime.utcnow()
        await db.commit()

        return {"message": "Account deactivated successfully"}

    @staticmethod
    async def reactivate_account(user_id: str, db: AsyncSession):
        """Reactivate user account"""
        result = await db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()

        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        if user.is_deleted:
            raise HTTPException(status_code=400,
                                detail="Cannot reactivate deleted account")

        if user.is_active:
            raise HTTPException(status_code=400,
                                detail="Account is already active")

        user.is_active = True
        user.deactivated_at = None
        await db.commit()

        return {"message": "Account reactivated successfully"}

    @staticmethod
    async def delete_account(user_id: str, db: AsyncSession):
        """Soft delete user account with data anonymization"""
        result = await db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()

        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        if user.is_deleted:
            raise HTTPException(status_code=400,
                                detail="Account already deleted")

        user.email = f"deleted_{user.id}@deleted.com"
        user.first_name = "Deleted"
        user.last_name = "User"
        user.password = ""
        user.is_active = False
        user.is_deleted = True
        user.deleted_at = datetime.utcnow()

        await db.commit()

        return {"message": "Account deleted successfully"}
