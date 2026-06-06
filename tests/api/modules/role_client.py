"""Role management API client."""
from api_client import BaseAPIClient


class RoleClient(BaseAPIClient):
    """Client for /api/roles endpoints."""

    def list_roles(self, page: int = 1, page_size: int = 10):
        return self._get("/api/roles", params={"page": page, "pageSize": page_size})

    def get_all_roles(self):
        return self._get("/api/roles/all")

    def get_role(self, role_id: int):
        return self._get(f"/api/roles/{role_id}")

    def create_role(self, role_name: str, role_code: str, description: str = None,
                    status: int = 1):
        return self._post("/api/roles", json={
            "roleName": role_name,
            "roleCode": role_code,
            "description": description or "",
            "status": status,
        })

    def update_role(self, role_id: int, **kwargs):
        return self._put(f"/api/roles/{role_id}", json=kwargs)

    def delete_role(self, role_id: int):
        return self._delete(f"/api/roles/{role_id}")
