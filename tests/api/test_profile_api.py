import pytest
import uuid
from datetime import timedelta
from httpx import AsyncClient
from app.core.security import create_access_token
from app.core.enums import UserRole


@pytest.mark.asyncio
class TestProfileAuthMiddleware:
    async def test_protected_route_with_valid_token(self, client: AsyncClient, create_test_user):
        user = await create_test_user()
        token = create_access_token({"sub": str(user.id), "role": user.role})

        response = await client.get(
            "/api/v1/profile/me",
            headers={"Authorization": f"Bearer {token}"}
        )

        assert response.status_code == 200
        data = response.json()
        assert data["email"] == user.email

    async def test_protected_route_with_invalid_token(self, client: AsyncClient):
        response = await client.get(
            "/api/v1/profile/me",
            headers={"Authorization": "Bearer invalid_token"}
        )

        assert response.status_code == 401
        assert response.json()["detail"] == "Invalid or expired token"

    async def test_protected_route_with_expired_token(self, client: AsyncClient, create_test_user):
        user = await create_test_user()
        token = create_access_token(
            {"sub": str(user.id), "role": user.role},
            expires_delta=timedelta(seconds=-10)
        )

        response = await client.get(
            "/api/v1/profile/me",
            headers={"Authorization": f"Bearer {token}"}
        )

        assert response.status_code == 401
        assert "expired" in response.json()["detail"].lower()

    async def test_protected_route_without_token(self, client: AsyncClient):
        response = await client.get("/api/v1/profile/me")
        assert response.status_code == 401
        assert response.json()["detail"] == "Not authenticated"

    async def test_update_my_profile_success(self, client: AsyncClient, create_test_user):
        user = await create_test_user()
        token = create_access_token({"sub": str(user.id), "role": user.role})

        update_data = {"first_name": "Updated", "last_name": "User"}

        response = await client.patch(
            "/api/v1/profile/me",
            headers={"Authorization": f"Bearer {token}"},
            json=update_data,
        )

        assert response.status_code == 200
        data = response.json()

        assert data["first_name"] == "Updated"
        assert data["last_name"] == "User"

    async def test_update_my_profile_not_authenticated(self, client: AsyncClient):
        response = await client.patch("/api/v1/profile/me", json={"first_name": "AA"})
        assert response.status_code == 401
        assert response.json()["detail"] == "Not authenticated"

    async def test_get_all_users_admin_only(self, client: AsyncClient, create_test_user):
        admin = await create_test_user(role=UserRole.ADMIN.value)
        token = create_access_token({"sub": str(admin.id), "role": admin.role})

        response = await client.get(
            "/api/v1/profile/",
            headers={"Authorization": f"Bearer {token}"}
        )

        assert response.status_code == 200
        assert isinstance(response.json(), list)

    async def test_get_all_users_forbidden_for_non_admin(self, client: AsyncClient, create_test_user):
        user = await create_test_user(role=UserRole.CUSTOMER.value)
        token = create_access_token({"sub": str(user.id), "role": user.role})

        response = await client.get(
            "/api/v1/profile/",
            headers={"Authorization": f"Bearer {token}"}
        )

        assert response.status_code == 403
        assert response.json()["detail"] == "Not authorized"

    async def test_admin_updates_other_user(self, client: AsyncClient, create_test_user):
        admin = await create_test_user(role=UserRole.ADMIN.value)
        user = await create_test_user()

        token = create_access_token({"sub": str(admin.id), "role": admin.role})

        update_data = {"first_name": "NewName"}

        response = await client.put(
            f"/api/v1/profile/{user.id}",
            headers={"Authorization": f"Bearer {token}"},
            json=update_data
        )

        assert response.status_code == 200
        assert response.json()["first_name"] == "NewName"

    async def test_admin_updates_nonexistent_user(self, client: AsyncClient, create_test_user):
        admin = await create_test_user(role=UserRole.ADMIN.value)
        token = create_access_token({"sub": str(admin.id), "role": admin.role})

        fake_id = uuid.UUID("00000000-0000-0000-0000-000000000999")

        response = await client.put(
            f"/api/v1/profile/{fake_id}",
            headers={"Authorization": f"Bearer {token}"},
            json={"first_name": "X"}
        )

        assert response.status_code == 404
        assert response.json()["detail"] == "User not found"

    async def test_non_admin_cannot_update_other_user(self, client: AsyncClient, create_test_user):
        user = await create_test_user(role=UserRole.CUSTOMER.value)
        token = create_access_token({"sub": str(user.id), "role": user.role})

        another = await create_test_user()

        response = await client.put(
            f"/api/v1/profile/{another.id}",
            headers={"Authorization": f"Bearer {token}"},
            json={"first_name": "Fail"}
        )

        assert response.status_code == 403
        assert response.json()["detail"] == "Not authorized"
