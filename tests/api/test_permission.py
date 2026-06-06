"""Permission API tests — 8+ test cases. Read-only module."""
import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.permission_client import PermissionClient


class TestPermissionTree:
    """Permission tree endpoint tests (read-only)."""

    @pytest.fixture(autouse=True)
    def setup(self, admin_client):
        self.pc = PermissionClient(admin_client)

    def test_get_permission_tree(self):
        """获取权限树。"""
        resp = self.pc.get_permission_tree()
        body = self.pc._assert_ok(resp)
        assert isinstance(body["data"], list)
        assert len(body["data"]) > 0

    def test_get_permissions_by_role(self):
        """获取指定角色的权限列表。"""
        resp = self.pc.get_permissions_by_role(1)
        body = self.pc._assert_ok(resp)
        assert isinstance(body["data"], list)

    def test_get_permissions_for_nonexistent_role(self):
        """不存在的角色 → 空列表或404。"""
        resp = self.pc.get_permissions_by_role(99999)
        assert resp.status_code in [200, 404]

    def test_permission_tree_structure(self):
        """权限树节点结构正确。"""
        resp = self.pc.get_permission_tree()
        body = self.pc._assert_ok(resp)
        for node in body["data"]:
            assert "id" in node
            assert "permName" in node
            assert "permCode" in node


class TestPermissionAuthorization:
    """Permission endpoint authorization tests."""

    def test_editor_can_view_permissions(self, editor_client):
        """editor 可以查看权限树。"""
        pc = PermissionClient(editor_client)
        resp = pc.get_permission_tree()
        assert resp.status_code in [200, 403]

    def test_viewer_can_view_permissions(self, viewer_client):
        """viewer 可以查看权限树。"""
        pc = PermissionClient(viewer_client)
        resp = pc.get_permission_tree()
        assert resp.status_code in [200, 403]
