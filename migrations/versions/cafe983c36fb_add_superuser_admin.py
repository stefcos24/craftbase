"""add superuser admin

Revision ID: cafe983c36fb
Revises: 111535a32848
Create Date: 2025-11-16 13:56:58.856486

"""
from datetime import datetime
import os
from sqlalchemy.dialects.postgresql import UUID
from typing import Sequence, Union

from alembic import op

from app.core.config import settings
from passlib.context import CryptContext
import uuid
from sqlalchemy.sql import table, column
from sqlalchemy import String, Boolean, DateTime

# revision identifiers, used by Alembic.
revision: str = 'cafe983c36fb'
down_revision: Union[str, Sequence[str], None] = '111535a32848'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""

    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

    if not settings.admin_email or not settings.admin_password:
        raise Exception("ADMIN_EMAIL and ADMIN_PASSWORD must be set in .env")

    hashed_password = pwd_context.hash(settings.admin_password)
    now = datetime.utcnow()

    users_table = table(
        "users",
        column("id", UUID),
        column("email", String),
        column("password", String),
        column("first_name", String),
        column("last_name", String),
        column("role", String),
        column("is_active", Boolean),
        column("is_superuser", Boolean),
        column("created_at", DateTime),
        column("updated_at", DateTime),
        column("deactivated_at", DateTime),
        column("deleted_at", DateTime),
        column("is_deleted", Boolean),
    )

    op.bulk_insert(
        users_table,
        [
            {
                "id": uuid.uuid4(),
                "email": settings.admin_email,
                "password": hashed_password,
                "first_name": "Admin",
                "last_name": "User",
                "role": "admin",
                "is_active": True,
                "is_superuser": True,
                "created_at": now,
                "updated_at": now,
                "deactivated_at": None,
                "deleted_at": None,
                "is_deleted": False,
            }
        ]
    )


def downgrade() -> None:
    """Downgrade schema."""
    admin_email = os.getenv("ADMIN_EMAIL")
    if admin_email:
        op.execute(f"DELETE FROM users WHERE email='{admin_email}'")
