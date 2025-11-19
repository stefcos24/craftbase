import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.profiles import ProfileOut, ProfileUpdate
from app.services.profile_service import ProfileService
from app.services.user_service import UserService
from app.core.enums import UserRole
from app.core.rbac import require_roles

router = APIRouter(prefix="/profile", tags=["Users"])


@router.get("/me", response_model=ProfileOut)
async def get_my_profile(
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """Return the currently authenticated user's profile."""
    user = await ProfileService.get_user_profile(db, current_user.id)
    if not user:
        raise HTTPException(status_code=404, detail="Profile not found")
    return user


@router.patch("/me", response_model=ProfileOut)
async def update_my_profile(
    profile_data: ProfileUpdate,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """Update the authenticated user's profile."""
    user = await ProfileService.update_user_profile(db, current_user.id, profile_data)
    if not user:
        raise HTTPException(status_code=404, detail="Profile not found")
    return user


@router.post("/me/deactivate")
async def deactivate_my_account(
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """Deactivate the authenticated user's account."""
    return await UserService.deactivate_account(str(current_user.id), db)


@router.post("/me/reactivate")
async def reactivate_my_account(
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """Reactivate the authenticated user's account."""
    return await UserService.reactivate_account(str(current_user.id), db)


@router.delete("/me")
async def delete_my_account(
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """Delete the authenticated user's account (soft delete with anonymization)."""
    return await UserService.delete_account(str(current_user.id), db)


@router.get("/", response_model=list[ProfileOut])
async def get_all_users(
    db: AsyncSession = Depends(get_db),
    _=Depends(require_roles(UserRole.ADMIN)),
):
    """List all users."""
    return await ProfileService.get_all_users(db)


@router.put("/{user_id}", response_model=ProfileOut)
async def update_user(
    user_id: uuid.UUID,
    profile_data: ProfileUpdate,
    db: AsyncSession = Depends(get_db),
    _=Depends(require_roles(UserRole.ADMIN)),
):
    """Admin: update another user's profile."""
    user = await ProfileService.update_other_user(db, user_id, profile_data)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user