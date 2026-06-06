"""User management API client."""
from api_client import BaseAPIClient


class UserClient(BaseAPIClient):
    """Client for /api/users endpoints."""

    def list_users(self, page: int = 1, page_size: int = 10,
                   keyword: str = None, status: int = None):
        params = {"page": page, "pageSize": page_size}
        if keyword:
            params["keyword"] = keyword
        if status is not None:
            params["status"] = status
        return self._get("/api/users", params=params)

    def get_user(self, user_id: int):
        return self._get(f"/api/users/{user_id}")

    def create_user(self, username: str, password: str, nickname: str = None,
                    email: str = None, phone: str = None,
                    status: int = 1, role_ids: list = None):
        return self._post("/api/users", json={
            "username": username,
            "password": password,
            "nickname": nickname or username,
            "email": email or f"{username}@test.com",
            "phone": phone or "13800000001",
            "status": status,
            "roleIds": role_ids or [],
        })

    def update_user(self, user_id: int, **kwargs):
        return self._put(f"/api/users/{user_id}", json=kwargs)

    def delete_user(self, user_id: int):
        return self._delete(f"/api/users/{user_id}")
