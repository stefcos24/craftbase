from fastapi import Depends, HTTPException, status
from app.core.dependencies import get_current_user
from app.core.enums import UserRole


def require_roles(*allowed_roles: UserRole):
    """
    RBAC dependency generator:
    require_roles(UserRole.ADMIN)
    require_roles(UserRole.CONTRACTOR, UserRole.ADMIN)
    """
    async def _role_checker(current_user=Depends(get_current_user)):
        if current_user.role not in [r.value for r in allowed_roles]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized"
            )
        return current_user

    return _role_checker
