"""Permission API client."""
from api_client import BaseAPIClient


class PermissionClient(BaseAPIClient):
    """Client for /api/permissions endpoints."""

    def get_permission_tree(self):
        return self._get("/api/permissions/tree")

    def get_permissions_by_role(self, role_id: int):
        return self._get(f"/api/permissions/role/{role_id}")
