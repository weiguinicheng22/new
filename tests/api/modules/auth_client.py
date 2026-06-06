"""Auth API client."""
from api_client import BaseAPIClient


class AuthClient(BaseAPIClient):
    """Client for /api/auth endpoints."""

    def login(self, username: str, password: str):
        return self._post("/api/auth/login", json={
            "username": username, "password": password
        })

    def register(self, username: str, password: str, nickname: str = None,
                 email: str = None, phone: str = None):
        return self._post("/api/auth/register", json={
            "username": username,
            "password": password,
            "nickname": nickname or username,
            "email": email or f"{username}@test.com",
            "phone": phone or "13800000001",
        })

    def refresh_token(self, refresh_token: str):
        return self._post("/api/auth/refresh", json={"refreshToken": refresh_token})

    def logout(self):
        return self._post("/api/auth/logout")

    def get_captcha(self):
        return self._get("/api/auth/captcha")

    def get_me(self, client):
        return client.get("/api/auth/me")

    def change_password(self, client, old_password: str, new_password: str):
        return client.put("/api/auth/password", json={
            "oldPassword": old_password,
            "newPassword": new_password,
        })
