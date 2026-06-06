"""Playwright UI tests for Role Management module (~15 test cases)."""
import pytest
import allure
from pages.login_page import LoginPage
from pages.role_page import RolePage


@pytest.fixture
def login_page(page, base_url):
    return LoginPage(page, base_url)


@pytest.fixture
def role_page(page, base_url):
    return RolePage(page, base_url)


@pytest.fixture(autouse=True)
def authenticated_user(login_page):
    login_page.navigate()
    login_page.login("admin", "admin123")
    login_page.wait_for_url("**/dashboard**", timeout=10000)


# ── P0: Role List ─────────────────────────────────────────────────────

class TestRoleList:
    """P0 role list page tests."""

    @allure.title("角色管理页面加载成功")
    @pytest.mark.p0
    @pytest.mark.smoke
    def test_role_list_loaded(self, role_page):
        role_page.navigate()
        role_page.assert_role_list_loaded()

    @allure.title("角色表格渲染")
    @pytest.mark.p0
    def test_role_table_rendered(self, role_page):
        role_page.navigate()
        role_page.wait_for_load_state("networkidle")
        assert role_page.page.locator(".el-table").is_visible(), \
            "Role table should be visible"

    @allure.title("新增角色按钮可见(admin)")
    @pytest.mark.p0
    def test_create_button_visible(self, role_page):
        role_page.navigate()
        assert role_page.create_button.is_visible(), \
            "Create role button should be visible for admin"

    @allure.title("角色表格包含必要列 — 角色名称/编码/描述/状态")
    @pytest.mark.p0
    def test_role_table_columns(self, role_page):
        role_page.navigate()
        role_page.wait_for_load_state("networkidle")
        for col in ["角色名称", "角色编码", "描述", "状态"]:
            header = role_page.page.locator(f".el-table__header:has-text('{col}')")
            assert header.is_visible(), f"Column '{col}' should be visible"


# ── P1: Role CRUD ─────────────────────────────────────────────────────

class TestRoleCRUD:
    """P1 role CRUD operation tests."""

    @allure.title("打开新增角色对话框")
    @pytest.mark.p1
    @pytest.mark.smoke
    def test_open_create_dialog(self, role_page):
        role_page.navigate()
        role_page.click_create()
        role_page.wait_for_load_state("networkidle")
        dialog = role_page.page.locator(".el-dialog:visible")
        assert dialog.is_visible(), "Role create dialog should open"

    @allure.title("新增角色 — 空名称表单校验")
    @pytest.mark.p1
    def test_create_role_empty_name(self, role_page):
        role_page.navigate()
        role_page.click_create()
        role_page.wait_for_load_state("networkidle")
        # Element Plus validates on submit — dialog stays open if validation fails
        role_page.submit()
        role_page.wait_for_load_state("networkidle")
        # If validation fails, dialog should still be visible (submit didn't close it)
        dialog = role_page.page.locator(".el-dialog:visible")
        assert dialog.is_visible(), "Dialog should stay open when validation fails"

    @allure.title("新增角色 — 填写表单并提交")
    @pytest.mark.p1
    def test_create_role_with_data(self, role_page):
        role_page.navigate()
        role_page.click_create()
        role_page.wait_for_load_state("networkidle")
        role_page.fill_role_name("PW_测试角色")
        role_page.fill_role_code("pw_test_role")
        role_page.fill_description("Playwright自动化创建的测试角色")
        role_page.submit()
        role_page.wait_for_load_state("networkidle")

    @allure.title("取消新增角色对话框")
    @pytest.mark.p1
    def test_cancel_create_dialog(self, role_page):
        role_page.navigate()
        role_page.click_create()
        role_page.wait_for_load_state("networkidle")
        cancel_btn = role_page.page.locator(".el-dialog:visible button:has-text('取消')")
        if cancel_btn.is_visible():
            cancel_btn.click()
        role_page.wait_for_load_state("networkidle")

    @allure.title("编辑角色 — 打开编辑对话框")
    @pytest.mark.p1
    def test_edit_role(self, role_page):
        role_page.navigate()
        role_page.wait_for_load_state("networkidle")
        row_count = role_page.get_row_count()
        if row_count > 0:
            role_page.click_edit(0)
            role_page.wait_for_load_state("networkidle")
            dialog = role_page.page.locator(".el-dialog:visible")
            assert dialog.is_visible(), "Edit role dialog should open"

    @allure.title("删除角色 — 取消确认")
    @pytest.mark.p1
    def test_delete_role_cancel(self, role_page):
        role_page.navigate()
        role_page.wait_for_load_state("networkidle")
        row_count = role_page.get_row_count()
        if row_count > 1:
            # Skip first row (super_admin has no delete button)
            role_page.click_delete(1)
            cancel_btn = role_page.page.locator(".el-popconfirm button:has-text('取消')")
            if cancel_btn.is_visible():
                cancel_btn.click()


# ── P1: Permission Assignment ─────────────────────────────────────────

class TestPermissionAssignment:
    """P1 permission tree assignment tests."""

    @allure.title("打开配置权限对话框 — 权限树可见")
    @pytest.mark.p1
    def test_permission_tree_dialog(self, role_page):
        role_page.navigate()
        role_page.wait_for_load_state("networkidle")
        row_count = role_page.get_row_count()
        if row_count > 0:
            row = role_page.el_table_row(0)
            perm_btn = row.locator("button:has-text('配置权限')")
            if perm_btn.is_visible():
                perm_btn.click()
                role_page.wait_for_load_state("networkidle")
                dialog = role_page.page.locator(".el-dialog:visible")
                assert dialog.is_visible(), "Permission dialog should open"
                tree = role_page.page.locator(".el-tree")
                assert tree.is_visible(), "Permission tree should be visible"

    @allure.title("配置权限 — 取消按钮关闭对话框")
    @pytest.mark.p1
    def test_permission_dialog_cancel(self, role_page):
        role_page.navigate()
        role_page.wait_for_load_state("networkidle")
        row_count = role_page.get_row_count()
        if row_count > 0:
            row = role_page.el_table_row(0)
            perm_btn = row.locator("button:has-text('配置权限')")
            if perm_btn.is_visible():
                perm_btn.click()
                role_page.wait_for_load_state("networkidle")
                cancel_btn = role_page.page.locator(".el-dialog:visible button:has-text('取消')")
                if cancel_btn.is_visible():
                    cancel_btn.click()


# ── P2: Role Edge Cases ───────────────────────────────────────────────

class TestRoleEdgeCases:
    """P2 role edge case tests."""

    @allure.title("快速连续点击新增按钮")
    @pytest.mark.p2
    def test_rapid_create_clicks(self, role_page):
        role_page.navigate()
        role_page.click_create()
        role_page.wait_for_load_state("networkidle")
        cancel_btn = role_page.page.locator(".el-dialog:visible button:has-text('取消')")
        if cancel_btn.is_visible():
            cancel_btn.click()
        role_page.wait_for_load_state("networkidle")
        role_page.click_create()
        role_page.wait_for_load_state("networkidle")

    @allure.title("表单状态开关可见")
    @pytest.mark.p2
    def test_status_switch_visible(self, role_page):
        role_page.navigate()
        role_page.click_create()
        role_page.wait_for_load_state("networkidle")
        switch = role_page.page.locator(".el-dialog:visible .el-switch")
        assert switch.is_visible(), "Status switch should be visible in role form"

    @allure.title("超长角色名称输入")
    @pytest.mark.p2
    def test_long_role_name(self, role_page):
        role_page.navigate()
        role_page.click_create()
        role_page.wait_for_load_state("networkidle")
        role_page.fill_role_name("测试" * 40)
        role_page.fill_role_code("test_code")
        role_page.submit()
        role_page.wait_for_load_state("networkidle")

    @allure.title("角色编码在编辑模式下隐藏")
    @pytest.mark.p2
    def test_role_code_hidden_in_edit(self, role_page):
        role_page.navigate()
        role_page.wait_for_load_state("networkidle")
        row_count = role_page.get_row_count()
        if row_count > 0:
            role_page.click_edit(0)
            role_page.wait_for_load_state("networkidle")
            code_input = role_page.page.locator(".el-dialog:visible input[placeholder*='编码']")
            assert code_input.count() == 0, "Role code input should be hidden in edit mode"


# ── P2: Role RBAC ─────────────────────────────────────────────────────

class TestRoleRBAC:
    """P2 role RBAC visibility tests."""

    @allure.title("[Editor] 角色管理菜单不可见")
    @pytest.mark.p2
    def test_editor_no_role_menu(self, page, base_url, login_page):
        # authenticated_user already logged in as admin — logout first
        page.evaluate("localStorage.clear()")
        page.goto(f"{base_url}/login")
        login_page.login("editor", "admin123")
        login_page.wait_for_load_state("networkidle")
        role_menu = page.locator(".el-menu :has-text('角色管理')")
        assert not role_menu.is_visible(), \
            "Editor should NOT see role management menu"

    @allure.title("[Editor] 直链访问角色管理被拦截")
    @pytest.mark.p2
    def test_editor_direct_access_role(self, page, base_url, login_page):
        page.evaluate("localStorage.clear()")
        page.goto(f"{base_url}/login")
        login_page.login("editor", "admin123")
        login_page.wait_for_load_state("networkidle")
        page.goto(f"{base_url}/role")
        page.wait_for_load_state("networkidle")
        assert "/403" in page.url or "/role" not in page.url, \
            f"Editor should be blocked from /role, but is on {page.url}"
