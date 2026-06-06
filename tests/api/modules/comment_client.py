"""Comment API client."""
from api_client import BaseAPIClient


class CommentClient(BaseAPIClient):
    """Client for /api/comments endpoints."""

    def list_comments(self, page: int = 1, page_size: int = 10,
                      news_id: int = None, status: int = None):
        params = {"page": page, "pageSize": page_size}
        if news_id:
            params["newsId"] = news_id
        if status is not None:
            params["status"] = status
        return self._get("/api/comments", params=params)

    def create_comment(self, news_id: int, content: str, parent_id: int = None):
        return self._post("/api/comments", json={
            "newsId": news_id,
            "content": content,
            "parentId": parent_id or 0,
        })

    def approve_comment(self, comment_id: int):
        return self._put(f"/api/comments/{comment_id}/approve")

    def reject_comment(self, comment_id: int):
        return self._put(f"/api/comments/{comment_id}/reject")

    def delete_comment(self, comment_id: int):
        return self._delete(f"/api/comments/{comment_id}")
