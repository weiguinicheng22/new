"""API test fixtures - login sessions, auth headers for each role."""
import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from common.http_client import HttpClient


# Credentials from Docker/init.sql seed data
CREDENTIALS = {
    "super_admin": {"username": "admin", "password": "admin123"},
    "editor": {"username": "editor", "password": "admin123"},
    "viewer": {"username": "viewer", "password": "admin123"},
}


@pytest.fixture(scope="session")
def client(base_url):
    """Base HTTP client without authentication."""
    return HttpClient(base_url)


@pytest.fixture(scope="session")
def admin_client(base_url):
    """Authenticated client as super_admin."""
    c = HttpClient(base_url)
    resp = c.post("/api/auth/login", json=CREDENTIALS["super_admin"])
    assert resp.status_code == 200, f"Admin login failed: {resp.text}"
    c.set_token(resp.json()["data"]["token"])
    return c


@pytest.fixture(scope="session")
def editor_client(base_url):
    """Authenticated client as editor."""
    c = HttpClient(base_url)
    resp = c.post("/api/auth/login", json=CREDENTIALS["editor"])
    assert resp.status_code == 200, f"Editor login failed: {resp.text}"
    c.set_token(resp.json()["data"]["token"])
    return c


@pytest.fixture(scope="session")
def viewer_client(base_url):
    """Authenticated client as viewer."""
    c = HttpClient(base_url)
    resp = c.post("/api/auth/login", json=CREDENTIALS["viewer"])
    assert resp.status_code == 200, f"Viewer login failed: {resp.text}"
    c.set_token(resp.json()["data"]["token"])
    return c


@pytest.fixture
def fresh_client(client):
    """A fresh client with no auth, cleaned between tests."""
    client.clear_token()
    yield client
    client.clear_token()
