from fastapi import FastAPI

from app.api.v1.auth import router as auth_router
from app.api.v1.profile import router as profile_router
app = FastAPI()

prefix = "/api/v1"

app.include_router(auth_router, prefix=prefix)
app.include_router(profile_router, prefix=prefix)
