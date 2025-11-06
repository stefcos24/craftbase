import pytest
from datetime import timedelta
from httpx import AsyncClient

from app.core.security import create_access_token

@pytest.mark.asyncio
class TestProfileAuthMiddleware:
    @pytest.mark.asyncio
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


    @pytest.mark.asyncio
    async def test_protected_route_with_invalid_token(self, client: AsyncClient):
        response = await client.get(
            "/api/v1/profile/me",
            headers={"Authorization": "Bearer invalid_token"}
        )

        assert response.status_code == 401
        assert response.json()["detail"] == "Invalid or expired token"


    @pytest.mark.asyncio
    async def test_protected_route_with_expired_token(self, client: AsyncClient, create_test_user):
        user = await create_test_user()
        token_data = {"sub": str(user.id), "role": user.role}

        token = create_access_token(token_data, expires_delta=timedelta(seconds=-10))

        response = await client.get(
            "/api/v1/profile/me",
            headers={"Authorization": f"Bearer {token}"}
        )

        assert response.status_code == 401
        assert "expired" in response.json()["detail"].lower()


    @pytest.mark.asyncio
    async def test_protected_route_without_token(self, client: AsyncClient):
        response = await client.get("/api/v1/profile/me")
        assert response.status_code == 401
        assert response.json()["detail"] == "Not authenticated"
