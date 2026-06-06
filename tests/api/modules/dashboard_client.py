"""Dashboard API client."""
from api_client import BaseAPIClient


class DashboardClient(BaseAPIClient):
    """Client for /api/dashboard endpoints."""

    def get_stats(self):
        return self._get("/api/dashboard/stats")

    def get_trend(self, days: int = 7):
        return self._get("/api/dashboard/trend", params={"days": days})

    def get_category_distribution(self):
        return self._get("/api/dashboard/category-distribution")
