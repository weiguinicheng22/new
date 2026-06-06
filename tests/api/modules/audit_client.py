"""Audit log API client."""
from api_client import BaseAPIClient


class AuditClient(BaseAPIClient):
    """Client for /api/audit-logs endpoints."""

    def list_audit_logs(self, page: int = 1, page_size: int = 10,
                         module: str = None, username: str = None):
        params = {"page": page, "pageSize": page_size}
        if module:
            params["module"] = module
        if username:
            params["username"] = username
        return self._get("/api/audit-logs", params=params)
