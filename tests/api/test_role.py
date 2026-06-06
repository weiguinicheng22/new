"""Role API tests — 16+ test cases. All created data is cleaned up after each test."""
import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.role_client import RoleClient
import common.data_generator as dg


class TestRoleCRUD:
    """Role CRUD workflow tests."""

    @pytest.fixture(autouse=True)
    def setup(self, admin_client):
        self.rc = RoleClient(admin_client)
        self._created_ids = []

    def _cleanup(self):
        for role_id in self._created_ids:
            try:
                self.rc.delete_role(role_id)
            except Exception:
                pass

    def test_list_roles(self):
        """分页查询角色列表（只读）。"""
        resp = self.rc.list_roles()
        body = self.rc._assert_ok(resp)
        data = body["data"]
        assert "records" in data
        assert len(data["records"]) > 0

    def test_get_all_roles(self):
        """获取全部角色（只读）。"""
        resp = self.rc.get_all_roles()
        body = self.rc._assert_ok(resp)
        assert isinstance(body["data"], list)
        assert len(body["data"]) > 0

    def test_get_role_by_id(self):
        """查询指定角色（只读）。"""
        resp = self.rc.get_role(1)
        body = self.rc._assert_ok(resp)
        assert body["data"]["id"] == 1

    def test_create_role(self):
        """创建角色。"""
        name = dg.random_role_name()
        code = dg.random_role_code()
        resp = self.rc.create_role(name, code, description="测试创建")
        body = self.rc._assert_ok(resp)
        self._created_ids.append(body["data"]["id"])
        assert body["data"]["roleName"] == name
        assert body["data"]["roleCode"] == code

    def test_create_duplicate_role_code(self):
        """重复角色编码应返回错误。"""
        code = dg.random_role_code()
        resp = self.rc.create_role(dg.random_role_name(), code)
        if resp.status_code == 200 and resp.json().get("data", {}).get("id"):
            self._created_ids.append(resp.json()["data"]["id"])
        resp = self.rc.create_role(dg.random_role_name(), code)
        assert resp.json()["code"] != 200

    def test_update_role(self):
        """更新角色描述。"""
        name = dg.random_role_name()
        code = dg.random_role_code()
        resp = self.rc.create_role(name, code)
        role_id = resp.json()["data"]["id"]
        self._created_ids.append(role_id)
        resp = self.rc.update_role(role_id, description="更新后的描述")
        body = self.rc._assert_ok(resp)
        assert body["data"]["description"] == "更新后的描述"

    def test_delete_role(self):
        """删除非系统角色（测试自身已清理）。"""
        resp = self.rc.create_role(dg.random_role_name(), dg.random_role_code())
        role_id = resp.json()["data"]["id"]
        resp = self.rc.delete_role(role_id)
        assert resp.status_code == 200
        resp = self.rc.get_role(role_id)
        assert resp.json()["code"] == 404

    def test_cannot_delete_super_admin(self):
        """不能删除 super_admin 角色。"""
        resp = self.rc.delete_role(1)
        assert resp.json()["code"] == 400

    def test_get_nonexistent_role(self):
        """不存在的角色返回 404（只读）。"""
        resp = self.rc.get_role(99999)
        assert resp.json()["code"] == 404

    def teardown_method(self):
        self._cleanup()


class TestRoleEdgeCases:
    """Role boundary/edge case tests."""

    @pytest.fixture(autouse=True)
    def setup(self, admin_client):
        self.rc = RoleClient(admin_client)
        self._created_ids = []

    def _cleanup(self):
        for role_id in self._created_ids:
            try:
                self.rc.delete_role(role_id)
            except Exception:
                pass

    def test_create_role_empty_name(self):
        """空角色名 → 400。"""
        resp = self.rc._post("/api/roles", json={"roleName": "", "roleCode": "test"})
        assert resp.status_code == 400

    def test_create_role_empty_code(self):
        """空角色编码 → 400。"""
        resp = self.rc._post("/api/roles", json={"roleName": "test", "roleCode": ""})
        assert resp.status_code == 400

    def test_pagination_boundary(self):
        """超大页码 → 空列表（只读）。"""
        resp = self.rc.list_roles(page=999)
        body = self.rc._assert_ok(resp)
        assert len(body["data"]["records"]) == 0

    def test_update_role_status(self):
        """更新角色状态。"""
        resp = self.rc.create_role(dg.random_role_name(), dg.random_role_code(), status=0)
        role_id = resp.json()["data"]["id"]
        self._created_ids.append(role_id)
        assert resp.json()["data"]["status"] == 0
        resp = self.rc.update_role(role_id, status=1)
        assert resp.json()["data"]["status"] == 1

    def teardown_method(self):
        self._cleanup()


class TestRoleAuthorization:
    """Role API authorization tests."""

    def test_editor_cannot_create_role(self, editor_client):
        """editor 不能创建角色。"""
        rc = RoleClient(editor_client)
        resp = rc.create_role(dg.random_role_name(), dg.random_role_code())
        assert resp.status_code == 403

    def test_viewer_cannot_list_roles(self, viewer_client):
        """viewer 不能查看角色列表。"""
        rc = RoleClient(viewer_client)
        resp = rc.list_roles()
        assert resp.status_code == 403

    def test_editor_cannot_delete_role(self, editor_client):
        """editor 不能删除角色。"""
        rc = RoleClient(editor_client)
        resp = rc.delete_role(2)
        assert resp.status_code == 403
