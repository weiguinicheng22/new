"""Enhanced requests.Session wrapper with retry, logging, and token management."""
import time
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from .logger import get_logger

logger = get_logger(__name__)


class HttpClient:
    """HTTP client with automatic retry, token injection, and request/response logging."""

    def __init__(self, base_url: str, max_retries: int = 3):
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.token = None

        retry_strategy = Retry(
            total=max_retries,
            backoff_factor=0.5,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["GET", "HEAD"]
        )
        adapter = HTTPAdapter(max_retries=retry_strategy)
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)

    def set_token(self, token: str):
        """Set Bearer token for subsequent requests."""
        self.token = token
        self.session.headers.update({"Authorization": f"Bearer {token}"})

    def clear_token(self):
        """Remove the Bearer token."""
        self.token = None
        self.session.headers.pop("Authorization", None)

    def _request(self, method: str, path: str, **kwargs) -> requests.Response:
        url = f"{self.base_url}{path}"
        logger.debug(f"Request: {method} {url} | params={kwargs.get('params')} | json={kwargs.get('json')}")

        start = time.time()
        resp = self.session.request(method, url, **kwargs)
        elapsed = int((time.time() - start) * 1000)

        logger.debug(
            f"Response: {resp.status_code} {resp.reason} | "
            f"elapsed={elapsed}ms | body={resp.text[:500]}"
        )
        return resp

    def get(self, path: str, **kwargs) -> requests.Response:
        return self._request("GET", path, **kwargs)

    def post(self, path: str, **kwargs) -> requests.Response:
        return self._request("POST", path, **kwargs)

    def put(self, path: str, **kwargs) -> requests.Response:
        return self._request("PUT", path, **kwargs)

    def delete(self, path: str, **kwargs) -> requests.Response:
        return self._request("DELETE", path, **kwargs)

    def close(self):
        self.session.close()
