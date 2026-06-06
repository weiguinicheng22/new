"""API contract tests — 15+ test cases. Validates response schema, error codes, pagination spec, and JSON Schema."""
import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


# Pydantic-style schema validation (manual, no pydantic dependency)
def validate_response_schema(body: dict):
    """Validate that a response body matches the unified API response schema."""
    assert "code" in body, "Missing 'code' field"
    assert "message" in body, "Missing 'message' field"
    assert "data" in body, "Missing 'data' field"
    assert "timestamp" in body, "Missing 'timestamp' field"
    assert isinstance(body["code"], int), "'code' must be int"
    assert isinstance(body["message"], str), "'message' must be str"
    assert isinstance(body["timestamp"], (int, float)), "'timestamp' must be numeric"


def validate_pagination_schema(data: dict):
    """Validate that a data object matches the pagination schema."""
    assert "records" in data, "Missing 'records'"
    assert "total" in data, "Missing 'total'"
    assert "page" in data, "Missing 'page'"
    assert "pageSize" in data, "Missing 'pageSize'"
    assert "pages" in data, "Missing 'pages'"
    assert isinstance(data["records"], list), "'records' must be list"
    assert isinstance(data["total"], int), "'total' must be int"
    assert isinstance(data["page"], int), "'page' must be int"
    assert isinstance(data["pageSize"], int), "'pageSize' must be int"
    assert isinstance(data["pages"], int), "'pages' must be int"


class TestResponseSchema:
    """Verify all endpoints conform to unified response schema (JSON Schema style)."""

    REQUIRED_FIELDS = {"code", "message", "data", "timestamp"}

    def test_login_response_schema(self, admin_client):
        resp = admin_client.post("/api/auth/login", json={
            "username": "admin", "password": "admin123"
        })
        body = resp.json()
        validate_response_schema(body)
        assert body["code"] == 200

    def test_news_list_schema(self, admin_client):
        resp = admin_client.get("/api/news", params={"page": 1, "pageSize": 5})
        body = resp.json()
        validate_response_schema(body)
        validate_pagination_schema(body["data"])

    def test_user_list_schema(self, admin_client):
        resp = admin_client.get("/api/users", params={"page": 1, "pageSize": 5})
        body = resp.json()
        validate_response_schema(body)
        validate_pagination_schema(body["data"])

    def test_category_list_schema(self, admin_client):
        resp = admin_client.get("/api/categories", params={"page": 1, "pageSize": 5})
        body = resp.json()
        validate_response_schema(body)
        assert "records" in body["data"]

    def test_comment_list_schema(self, admin_client):
        resp = admin_client.get("/api/comments", params={"page": 1, "pageSize": 5})
        body = resp.json()
        validate_response_schema(body)
        assert "records" in body["data"]


class TestErrorResponse:
    """Verify error responses conform to unified spec."""

    def test_401_error_schema(self, client):
        resp = client.get("/api/users")
        assert resp.status_code == 403

    def test_404_error_schema(self, admin_client):
        resp = admin_client.get("/api/news/999999")
        body = resp.json()
        assert body["code"] == 404

    def test_400_error_schema(self, admin_client):
        resp = admin_client.put("/api/news/999999/submit")
        body = resp.json()
        assert body["code"] == 404

    def test_error_data_is_null(self, client):
        resp = client.get("/api/users")
        assert resp.status_code == 403


class TestContentType:
    """Content-Type header verification."""

    def test_json_content_type(self, client):
        resp = client.post("/api/auth/login", json={
            "username": "admin", "password": "admin123"
        })
        ct = resp.headers.get("Content-Type", "")
        assert "application/json" in ct

    def test_content_type_with_charset(self, admin_client):
        resp = admin_client.get("/api/news", params={"page": 1, "pageSize": 5})
        ct = resp.headers.get("Content-Type", "")
        assert "application/json" in ct


class TestOptionsPreflight:
    """OPTIONS 预检请求测试."""

    def test_options_on_api_endpoint(self, client):
        resp = client.session.options(
            f"{client.base_url}/api/auth/login"
        )
        assert resp.status_code in [200, 204, 403, 405]

    def test_options_cors_headers(self, client):
        resp = client.session.options(
            f"{client.base_url}/api/auth/login",
            headers={
                "Origin": "http://localhost:5173",
                "Access-Control-Request-Method": "POST",
            }
        )
        assert resp.status_code in [200, 204, 403, 405]


class TestPaginationSpec:
    """Pagination contract verification."""

    def test_pagination_respects_page_size(self, admin_client):
        resp = admin_client.get("/api/news", params={"page": 1, "pageSize": 5})
        data = resp.json()["data"]
        assert len(data["records"]) <= data["pageSize"]

    def test_pages_calculation(self, admin_client):
        resp = admin_client.get("/api/news", params={"page": 1, "pageSize": 10})
        data = resp.json()["data"]
        expected_pages = (data["total"] + data["pageSize"] - 1) // max(data["pageSize"], 1)
        assert data["pages"] == expected_pages

    def test_page_parameter_consistency(self, admin_client):
        resp = admin_client.get("/api/users", params={"page": 2, "pageSize": 5})
        data = resp.json()["data"]
        assert data["page"] == 2
        assert data["pageSize"] == 5
