"""News API client."""
from api_client import BaseAPIClient


class NewsClient(BaseAPIClient):
    """Client for /api/news endpoints."""

    def list_news(self, page: int = 1, page_size: int = 10, keyword: str = None,
                  status: str = None, category_id: int = None):
        params = {"page": page, "pageSize": page_size}
        if keyword:
            params["keyword"] = keyword
        if status:
            params["status"] = status
        if category_id:
            params["categoryId"] = category_id
        return self._get("/api/news", params=params)

    def get_news(self, news_id: int):
        return self._get(f"/api/news/{news_id}")

    def create_news(self, title: str, content: str, summary: str = None,
                    category_id: int = None, status: str = "draft",
                    cover_url: str = None, is_top: bool = False):
        return self._post("/api/news", json={
            "title": title,
            "content": content,
            "summary": summary or "Summary",
            "categoryId": category_id or 1,
            "status": status,
            "coverUrl": cover_url,
            "isTop": is_top,
        })

    def update_news(self, news_id: int, **kwargs):
        return self._put(f"/api/news/{news_id}", json=kwargs)

    def delete_news(self, news_id: int):
        return self._delete(f"/api/news/{news_id}")

    def submit_news(self, news_id: int):
        return self._put(f"/api/news/{news_id}/submit")

    def approve_news(self, news_id: int):
        return self._put(f"/api/news/{news_id}/approve")

    def reject_news(self, news_id: int, reason: str = "内容不恰当"):
        return self._put(f"/api/news/{news_id}/reject", json={"rejectReason": reason})

    def publish_news(self, news_id: int):
        return self._put(f"/api/news/{news_id}/publish")

    def unpublish_news(self, news_id: int):
        return self._put(f"/api/news/{news_id}/unpublish")
