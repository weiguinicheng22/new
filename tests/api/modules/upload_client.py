"""File upload API client."""
from api_client import BaseAPIClient
import io


class UploadClient(BaseAPIClient):
    """Client for /api/upload endpoints."""

    def upload_image(self, filename: str, content: bytes, content_type: str = "image/jpeg"):
        """Upload an image file."""
        files = {"file": (filename, io.BytesIO(content), content_type)}
        return self.client.session.post(
            f"{self.client.base_url}/api/upload/image",
            files=files,
            headers={"Authorization": self.client.session.headers.get("Authorization", "")}
        )
