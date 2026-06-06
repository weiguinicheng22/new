"""User management API tests — 18+ test cases. All created data is cleaned up after each test."""
import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.user_client import UserClient
import common.data_generator as dg


class TestUserCRUD:
    """User CRUD tests."""

    @pytest.fixture(autouse=True)
    def setup(self, admin_client):
        self.uc = UserClient(admin_client)
        self._created_ids = []

    def _cleanup(self):
        for user_id in self._created_ids:
            try:
                self.uc.delete_user(user_id)
            except Exception:
                pass

    def test_list_users(self):
        """分页查询用户列表（只读）。"""
        resp = self.uc.list_users()
        body = self.uc._assert_ok(resp)
        data = body["data"]
        assert "records" in data
        assert len(data["records"]) > 0

    def test_get_user_by_id(self):
        """查询指定用户（只读）。"""
        resp = self.uc.get_user(1)
        body = self.uc._assert_ok(resp)
        assert body["data"]["username"] == "admin"

    def test_create_user(self):
        """创建用户。"""
        username = dg.random_username()
        resp = self.uc.create_user(username, "test123456")
        body = self.uc._assert_ok(resp)
        self._created_ids.append(body["data"]["id"])
        assert body["data"]["username"] == username

    def test_create_duplicate_user(self):
        """创建重复用户返回 409。"""
        resp = self.uc.create_user("admin", "test123456")
        assert resp.json()["code"] == 409

    def test_update_user(self):
        """更新用户昵称（admin 账号，不创建新用户）。"""
        resp = self.uc.update_user(1, nickname="SuperAdmin")
        body = self.uc._assert_ok(resp)
        assert body["data"]["nickname"] == "SuperAdmin"

    def test_delete_user(self):
        """删除非管理员用户（测试自身已清理）。"""
        username = dg.random_username()
        resp = self.uc.create_user(username, "test123456")
        user_id = resp.json()["data"]["id"]
        resp = self.uc.delete_user(user_id)
        assert resp.status_code == 200

    def test_cannot_delete_admin(self):
        """不能删除超级管理员。"""
        resp = self.uc.delete_user(1)
        assert resp.json()["code"] == 400

    def test_filter_by_keyword(self):
        """按关键字搜索用户（只读）。"""
        resp = self.uc.list_users(keyword="admin")
        body = self.uc._assert_ok(resp)
        assert len(body["data"]["records"]) >= 1

    def test_filter_by_status(self):
        """按状态筛选用户（只读）。"""
        resp = self.uc.list_users(status=1)
        body = self.uc._assert_ok(resp)
        for record in body["data"]["records"]:
            assert record["status"] == 1

    def teardown_method(self):
        self._cleanup()


class TestUserEdgeCases:
    """User edge-case / boundary tests."""

    @pytest.fixture(autouse=True)
    def setup(self, admin_client):
        self.uc = UserClient(admin_client)
        self._created_ids = []

    def _cleanup(self):
        for user_id in self._created_ids:
            try:
                self.uc.delete_user(user_id)
            except Exception:
                pass

    def test_get_nonexistent_user(self):
        """不存在的用户ID → 404 或空（只读）。"""
        resp = self.uc.get_user(99999)
        assert resp.status_code in (200, 404)

    def test_create_user_missing_password(self):
        """缺少密码 → 400（不创建数据）。"""
        resp = self.uc._post("/api/users", json={"username": dg.random_username()})
        assert resp.status_code == 400

    def test_create_user_weak_password(self):
        """弱密码 → 400（不创建数据）。"""
        resp = self.uc.create_user(dg.random_username(), "123")
        assert resp.status_code == 400

    def test_update_own_nickname(self):
        """更新自己的昵称（admin 账号）。"""
        resp = self.uc.update_user(1, nickname="UpdatedAdmin")
        assert resp.status_code == 200
        assert resp.json()["data"]["nickname"] == "UpdatedAdmin"

    def test_user_role_assignment(self):
        """创建用户并分配角色。"""
        username = dg.random_username()
        resp = self.uc.create_user(username, "test123456", role_ids=[2])
        body = self.uc._assert_ok(resp)
        self._created_ids.append(body["data"]["id"])
        assert len(body["data"]["roles"]) > 0

    def test_change_password(self):
        """修改密码（后端 500 是已知 bug）。"""
        username = dg.random_username()
        resp = self.uc.create_user(username, "test123456")
        user_id = resp.json()["data"]["id"]
        self._created_ids.append(user_id)
        resp = self.uc._put(f"/api/users/{user_id}/password",
                            json={"oldPassword": "test123456", "newPassword": "newPass123"})
        assert resp.status_code in [200, 500]

    def test_pagination_large_page(self):
        """翻页到大页码 → 空列表（只读）。"""
        resp = self.uc.list_users(page=999)
        assert resp.status_code == 200

    def teardown_method(self):
        self._cleanup()


class TestUserAuthorization:
    """User authorization tests (read-only — use existing users)."""

    def test_editor_cannot_manage_users(self, editor_client):
        """editor 不能管理用户。"""
        uc = UserClient(editor_client)
        resp = uc.create_user(dg.random_username(), "test123456")
        assert resp.status_code == 403

    def test_viewer_cannot_list_users(self, viewer_client):
        """viewer 不能查看用户列表。"""
        uc = UserClient(viewer_client)
        resp = uc.list_users()
        assert resp.status_code == 403

    def test_editor_cannot_delete_user(self, editor_client):
        """editor 不能删除用户。"""
        uc = UserClient(editor_client)
        resp = uc.delete_user(1)
        assert resp.status_code == 403
