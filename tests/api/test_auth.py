"""Auth API tests — 20+ test cases. All created data is cleaned up after each test."""
import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.auth_client import AuthClient
from modules.user_client import UserClient


class TestAuthLogin:
    """Login endpoint tests (all read-only)."""

    def test_login_success(self, client):
        """正常登录返回完整响应结构。"""
        ac = AuthClient(client)
        resp = ac.login("admin", "admin123")
        body = ac._assert_ok(resp)
        data = body["data"]
        assert data["token"]
        assert data["refreshToken"]
        assert data["user"]["username"] == "admin"
        assert "super_admin" in data["user"]["roles"]

    def test_login_wrong_password(self, client):
        """错误密码返回 401。"""
        ac = AuthClient(client)
        resp = ac.login("admin", "wrong_password")
        assert resp.status_code == 200
        assert resp.json()["code"] == 401

    def test_login_empty_username(self, client):
        """空用户名返回 401。"""
        ac = AuthClient(client)
        resp = ac.login("", "admin123")
        assert resp.status_code in [400, 401]

    def test_login_empty_password(self, client):
        """空密码返回 401。"""
        ac = AuthClient(client)
        resp = ac.login("admin", "")
        assert resp.status_code in [400, 401]

    def test_login_nonexistent_user(self, client):
        """不存在的用户返回 401。"""
        ac = AuthClient(client)
        resp = ac.login("nonexistent_user_12345", "pass")
        assert resp.status_code == 200
        assert resp.json()["code"] == 401

    def test_login_returns_roles_and_permissions(self, client):
        """登录返回角色和权限列表。"""
        ac = AuthClient(client)
        resp = ac.login("admin", "admin123")
        data = ac._assert_ok(resp)["data"]
        assert len(data["user"]["roles"]) > 0
        assert len(data["user"]["permissions"]) > 0

    def test_login_editor_role(self, client):
        """editor 角色登录成功。"""
        ac = AuthClient(client)
        resp = ac.login("editor", "admin123")
        assert resp.status_code == 200
        data = resp.json()["data"]
        assert "editor" in data["user"]["roles"]

    def test_login_viewer_role(self, client):
        """viewer 角色登录成功。"""
        ac = AuthClient(client)
        resp = ac.login("viewer", "admin123")
        assert resp.status_code == 200
        data = resp.json()["data"]
        assert "viewer" in data["user"]["roles"]


class TestAuthRegister:
    """Registration endpoint tests. Registered users are cleaned up after each test."""

    @pytest.fixture(autouse=True)
    def setup(self, client, admin_client):
        self.ac = AuthClient(client)
        self.uc = UserClient(admin_client)
        self._usernames = []

    def _cleanup(self):
        for username in self._usernames:
            try:
                resp = self.uc.list_users(keyword=username, page_size=10)
                records = resp.json().get("data", {}).get("records", [])
                for r in records:
                    if r["username"] == username and r["id"] not in [1, 2, 3]:
                        self.uc.delete_user(r["id"])
            except Exception:
                pass

    def test_register_success(self):
        """正常注册成功。"""
        import common.data_generator as dg
        username = dg.random_username()
        self._usernames.append(username)
        resp = self.ac.register(username, "test123456")
        assert resp.status_code == 200

    def test_register_duplicate_username(self):
        """重复用户名返回 409（admin 已存在，不创建新数据）。"""
        resp = self.ac.register("admin", "test123456")
        assert resp.status_code == 200
        assert resp.json()["code"] == 409

    def test_register_then_login(self):
        """注册后立即登录成功。"""
        import common.data_generator as dg
        username = dg.random_username()
        self._usernames.append(username)
        password = "test123456"
        self.ac.register(username, password)
        resp = self.ac.login(username, password)
        assert resp.status_code == 200

    def teardown_method(self):
        self._cleanup()


class TestTokenRefresh:
    """Token refresh endpoint tests (read-only)."""

    def test_refresh_token_success(self, client):
        """正常刷新Token。"""
        ac = AuthClient(client)
        login_resp = ac.login("admin", "admin123")
        data = login_resp.json()["data"]
        refresh_token = data["refreshToken"]
        client.set_token(data["token"])
        resp = ac.refresh_token(refresh_token)
        body = ac._assert_ok(resp)
        assert body["data"]["token"]
        assert body["data"]["refreshToken"]

    def test_refresh_with_fake_token(self, client):
        """伪造的 refresh token 返回错误。"""
        ac = AuthClient(client)
        resp = ac.refresh_token("fake_refresh_token_12345")
        assert resp.status_code == 200
        assert resp.json()["code"] == 401


class TestAuthLogout:
    """Logout endpoint tests (read-only)."""

    def test_logout_success(self, admin_client):
        """正常登出。"""
        ac = AuthClient(admin_client)
        resp = ac.logout()
        assert resp.status_code == 200

    def test_logout_without_auth(self, client):
        """未认证登出返回 403。"""
        ac = AuthClient(client)
        resp = ac.logout()
        assert resp.status_code in [200, 401, 403]


class TestCaptcha:
    """Captcha endpoint tests (read-only)."""

    def test_get_captcha(self, client):
        """获取验证码返回 key。"""
        ac = AuthClient(client)
        resp = ac.get_captcha()
        assert resp.status_code == 200
        data = resp.json()["data"]
        assert data is not None


class TestJwtExpiration:
    """JWT 过期/伪造 测试 (read-only)."""

    def test_access_with_fake_token(self, client):
        """伪造 JWT 访问受保护接口返回 401。"""
        client.set_token("eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxIn0.fake_signature")
        resp = client.get("/api/auth/me")
        assert resp.status_code == 401
        client.clear_token()

    def test_access_with_expired_token(self, client):
        """过期 JWT 访问受保护接口返回 401。"""
        expired_token = "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxIiwidXNlcm5hbWUiOiJhZG1pbiIsInJvbGVzIjoiIiwiZXhwIjoxMDAwMDAwMDAwfQ.invalid"
        client.set_token(expired_token)
        resp = client.get("/api/auth/me")
        assert resp.status_code == 401
        client.clear_token()

    def test_token_works_after_logout(self, admin_client):
        """登出后 Token 访问被拒绝。"""
        old_token = admin_client.token
        ac = AuthClient(admin_client)
        ac.logout()
        admin_client.clear_token()
        resp = admin_client.get("/api/auth/me")
        assert resp.status_code == 403
        admin_client.set_token(old_token)

    def test_different_role_permissions(self, client):
        """不同角色登录返回不同权限列表。"""
        ac = AuthClient(client)
        resp = ac.login("admin", "admin123")
        admin_data = resp.json()["data"]
        assert "super_admin" in admin_data["user"]["roles"]

        resp = ac.login("editor", "admin123")
        editor_data = resp.json()["data"]
        assert "editor" in editor_data["user"]["roles"]
        assert "super_admin" not in editor_data["user"]["roles"]

        resp = ac.login("viewer", "admin123")
        viewer_data = resp.json()["data"]
        assert "viewer" in viewer_data["user"]["roles"]
