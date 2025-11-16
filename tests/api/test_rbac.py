import pytest
from app.core.enums import UserRole
from app.core.security import create_access_token


@pytest.mark.asyncio
class TestRBAC:
    async def test_admin_access_allowed(self, client, create_test_user):
        admin = await create_test_user(role=UserRole.ADMIN.value)
        token = create_access_token({"sub": str(admin.id), "role": admin.role})

        response = await client.get(
            "/api/v1/profile/",
            headers={"Authorization": f"Bearer {token}"}
        )

        assert response.status_code == 200

    async def test_customer_access_denied_for_admin_route(self, client, create_test_user):
        user = await create_test_user(role=UserRole.CUSTOMER.value)
        token = create_access_token({"sub": str(user.id), "role": user.role})

        response = await client.get(
            "/api/v1/profile/",
            headers={"Authorization": f"Bearer {token}"}
        )

        assert response.status_code == 403
        assert response.json()["detail"] == "Not authorized"

    async def test_contractor_access_denied_for_admin_route(self, client, create_test_user):
        user = await create_test_user(role=UserRole.CONTRACTOR.value)
        token = create_access_token({"sub": str(user.id), "role": user.role})

        response = await client.get(
            "/api/v1/profile/",
            headers={"Authorization": f"Bearer {token}"}
        )

        assert response.status_code == 403
        assert response.json()["detail"] == "Not authorized"

    async def test_contractor_cannot_update_other_user(self, client, create_test_user):
        user = await create_test_user(role=UserRole.CONTRACTOR.value)
        token = create_access_token({"sub": str(user.id), "role": user.role})

        another = await create_test_user()

        response = await client.put(
            f"/api/v1/profile/{another.id}",
            headers={"Authorization": f"Bearer {token}"},
            json={"first_name": "Fail"}
        )

        assert response.status_code == 403
        assert response.json()["detail"] == "Not authorized"
