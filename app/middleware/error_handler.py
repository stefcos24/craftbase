from typing import Union
from fastapi import Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from sqlalchemy.exc import SQLAlchemyError
import logging

logger = logging.getLogger(__name__)


class AppException(Exception):
    """Base application exception"""

    def __init__(
            self,
            message: str,
            code: str,
            status_code: int = status.HTTP_400_BAD_REQUEST,
            details: dict = None
    ):
        self.message = message
        self.code = code
        self.status_code = status_code
        self.details = details or {}
        super().__init__(self.message)


async def global_exception_handler(
        request: Request,
        exc: Exception
) -> JSONResponse:
    """Global exception handler for all unhandled exceptions"""

    request_id = request.headers.get("X-Request-ID", "unknown")

    # Handle custom app exceptions
    if isinstance(exc, AppException):
        logger.warning(
            f"App exception: {exc.code}",
            extra={
                "request_id": request_id,
                "path": request.url.path,
                "code": exc.code,
                "details": exc.details
            }
        )
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": {
                    "code": exc.code,
                    "message": exc.message,
                    "details": exc.details,
                    "request_id": request_id
                }
            }
        )

    # Handle validation errors
    if isinstance(exc, RequestValidationError):
        logger.warning(
            "Validation error",
            extra={
                "request_id": request_id,
                "path": request.url.path,
                "errors": exc.errors()
            }
        )
        return JSONResponse(
            status_code=422,
            content={
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": "Request validation failed",
                    "details": {"errors": exc.errors()},
                    "request_id": request_id
                }
            }
        )

    # Handle database errors
    if isinstance(exc, SQLAlchemyError):
        logger.error(
            "Database error",
            extra={
                "request_id": request_id,
                "path": request.url.path,
                "error": str(exc)
            },
            exc_info=True
        )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "error": {
                    "code": "DATABASE_ERROR",
                    "message": "A database error occurred",
                    "details": {},
                    "request_id": request_id
                }
            }
        )

    # Handle all other exceptions
    logger.error(
        "Unhandled exception",
        extra={
            "request_id": request_id,
            "path": request.url.path,
            "exception_type": type(exc).__name__
        },
        exc_info=True
    )

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": {
                "code": "INTERNAL_SERVER_ERROR",
                "message": "An unexpected error occurred",
                "details": {},
                "request_id": request_id
            }
        }
    )


# Common exception classes
class NotFoundException(AppException):
    def __init__(self, resource: str, identifier: Union[str, int]):
        super().__init__(
            message=f"{resource} with ID {identifier} not found",
            code="NOT_FOUND",
            status_code=status.HTTP_404_NOT_FOUND,
            details={"resource": resource, "id": str(identifier)}
        )


class UnauthorizedException(AppException):
    def __init__(self, message: str = "Authentication required"):
        super().__init__(
            message=message,
            code="UNAUTHORIZED",
            status_code=status.HTTP_401_UNAUTHORIZED
        )


class ForbiddenException(AppException):
    def __init__(self, message: str = "Access forbidden"):
        super().__init__(
            message=message,
            code="FORBIDDEN",
            status_code=status.HTTP_403_FORBIDDEN
        )


class ConflictException(AppException):
    def __init__(self, message: str, details: dict = None):
        super().__init__(
            message=message,
            code="CONFLICT",
            status_code=status.HTTP_409_CONFLICT,
            details=details
        )


class BadRequestException(AppException):
    def __init__(self, message: str, details: dict = None):
        super().__init__(
            message=message,
            code="BAD_REQUEST",
            status_code=status.HTTP_400_BAD_REQUEST,
            details=details
        )
