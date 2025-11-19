from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError

from app.api.v1.auth import router as auth_router
from app.api.v1.profile import router as profile_router
from app.middleware.error_handler import global_exception_handler

app = FastAPI(title="Craftbase API", version="1.0.0")

app.add_exception_handler(Exception, global_exception_handler)
app.add_exception_handler(RequestValidationError, global_exception_handler)

prefix = "/api/v1"

app.include_router(auth_router, prefix=prefix)
app.include_router(profile_router, prefix=prefix)
