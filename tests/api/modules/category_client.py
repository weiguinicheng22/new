"""Category API client."""
from api_client import BaseAPIClient


class CategoryClient(BaseAPIClient):
    """Client for /api/categories endpoints."""

    def list_categories(self, page: int = 1, page_size: int = 10):
        return self._get("/api/categories", params={"page": page, "pageSize": page_size})

    def get_all_categories(self):
        return self._get("/api/categories/all")

    def get_category(self, cat_id: int):
        return self._get(f"/api/categories/{cat_id}")

    def create_category(self, name: str, description: str = None,
                        parent_id: int = 0, sort_order: int = 0, status: int = 1):
        return self._post("/api/categories", json={
            "name": name,
            "description": description or f"Description for {name}",
            "parentId": parent_id,
            "sortOrder": sort_order,
            "status": status,
        })

    def update_category(self, cat_id: int, **kwargs):
        return self._put(f"/api/categories/{cat_id}", json=kwargs)

    def delete_category(self, cat_id: int):
        return self._delete(f"/api/categories/{cat_id}")
