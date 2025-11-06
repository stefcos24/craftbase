import pytest


@pytest.mark.asyncio
class TestAuthRegister:
    async def test_register_api_success(self, client):
        payload = {
            "email": "apitestclass@example.com",
            "password": "password123",
            "first_name": "API",
            "last_name": "Test Class",
            "role": "customer",
        }

        response = await client.post("/api/v1/auth/register", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == payload["email"]
        assert "id" in data

    async def test_register_duplicate_email(self, client):
        payload = {
            "email": "dupclass@example.com",
            "password": "password123",
            "first_name": "Dup",
            "last_name": "User Class",
            "role": "contractor",
        }

        res1 = await client.post("/api/v1/auth/register", json=payload)
        assert res1.status_code == 200

        res2 = await client.post("/api/v1/auth/register", json=payload)
        assert res2.status_code == 400
        assert res2.json()["detail"] == "Email already registered"

@pytest.mark.asyncio
class TestAuthLogin:
    async def test_login_success(self, client, create_test_user):
        await create_test_user(email="apitest@example.com", password="password123")

        payload = {
            "email": "apitest@example.com",
            "password": "password123",
        }
        response = await client.post("/api/v1/auth/login", json=payload)

        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["user"]["email"] == payload["email"]

    async def test_login_invalid_password(self, client, create_test_user):
        await create_test_user(email="wrongpass@example.com", password="password123")

        payload = {
            "email": "wrongpass@example.com",
            "password": "incorrect",
        }
        response = await client.post("/api/v1/auth/login", json=payload)
        assert response.status_code == 401
        assert response.json()["detail"] == "Invalid email or password"

    async def test_login_invalid_email(self, client):
        payload = {
            "email": "notfound@example.com",
            "password": "password123",
        }
        response = await client.post("/api/v1/auth/login", json=payload)
        assert response.status_code == 401
        assert response.json()["detail"] == "Invalid email or password"
