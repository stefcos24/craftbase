from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.token import TokenResponse
from app.services.user_service import UserService
from app.db.session import get_db
from app.schemas.user import UserCreate, UserOut, UserLogin

router = APIRouter(prefix="/auth", tags=["Auth"])

@router.post("/register", response_model=UserOut)
async def register(user_in: UserCreate, db: AsyncSession = Depends(get_db)):
    result = await UserService.register_user(user_in, db)
    return result["user"]

@router.post("/login", response_model=TokenResponse)
async def login(user_in: UserLogin, db: AsyncSession = Depends(get_db)):
    result = await UserService.login_user(user_in.email, user_in.password, db)
    return {
        "access_token": result["access_token"],
        "refresh_token": result["refresh_token"],
        "user": result["user"]
    }

@router.post("/login-form")
async def login_form(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db)
):
    result = await UserService.login_user(form_data.username, form_data.password, db)
    return {
        "access_token": result["access_token"],
        "refresh_token": result["refresh_token"],
        "token_type": "bearer"
    }