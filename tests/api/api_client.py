"""Base API Client wrapper for structured API access."""
from common.http_client import HttpClient


class BaseAPIClient:
    """Base class for API resource clients."""

    def __init__(self, client: HttpClient):
        self.client = client

    def _get(self, path: str, **kwargs):
        return self.client.get(path, **kwargs)

    def _post(self, path: str, **kwargs):
        return self.client.post(path, **kwargs)

    def _put(self, path: str, **kwargs):
        return self.client.put(path, **kwargs)

    def _delete(self, path: str, **kwargs):
        return self.client.delete(path, **kwargs)

    @staticmethod
    def _assert_ok(resp, expected_status: int = 200):
        assert resp.status_code == expected_status, (
            f"Expected {expected_status}, got {resp.status_code}: {resp.text}"
        )
        body = resp.json()
        assert body["code"] == 200, f"Expected code 200, got {body.get('code')}: {body.get('message')}"
        return body
