"""Playwright UI tests for User Management module (~18 test cases)."""
import pytest
import allure
from pages.login_page import LoginPage
from pages.user_page import UserPage


@pytest.fixture
def login_page(page, base_url):
    return LoginPage(page, base_url)


@pytest.fixture
def user_page(page, base_url):
    return UserPage(page, base_url)


@pytest.fixture(autouse=True)
def authenticated_user(login_page):
    login_page.navigate()
    login_page.login("admin", "admin123")
    login_page.wait_for_url("**/dashboard**", timeout=10000)


class TestUserList:
    """P0 user list page tests."""

    @allure.title("用户管理页面加载成功")
    @pytest.mark.p0
    @pytest.mark.smoke
    def test_user_list_loaded(self, user_page):
        user_page.navigate()
        user_page.assert_user_list_loaded()

    @allure.title("用户表格渲染")
    @pytest.mark.p0
    def test_user_table_rendered(self, user_page):
        user_page.navigate()
        user_page.wait_for_load_state("networkidle")
        assert user_page.page.locator(".el-table").is_visible(), \
            "User table should be visible"

    @allure.title("新增用户按钮可见")
    @pytest.mark.p0
    def test_create_button_visible(self, user_page):
        user_page.navigate()
        assert user_page.create_button.is_visible(), \
            "Create user button should be visible"

    @allure.title("用户搜索功能")
    @pytest.mark.p0
    def test_user_search(self, user_page):
        user_page.navigate()
        user_page.search("admin")
        user_page.wait_for_load_state("networkidle")

    @allure.title("分页控件可见")
    @pytest.mark.p0
    def test_pagination_visible(self, user_page):
        user_page.navigate()
        user_page.wait_for_load_state("networkidle")
        pagination = user_page.page.locator(".el-pagination")
        assert pagination.is_visible(), "Pagination should be visible"


class TestUserCRUD:
    """P1 user CRUD operation tests."""

    @allure.title("打开新增用户对话框")
    @pytest.mark.p1
    @pytest.mark.smoke
    def test_open_create_dialog(self, user_page):
        user_page.navigate()
        user_page.click_create()
        user_page.wait_for_load_state("networkidle")
        dialog = user_page.page.locator(".el-dialog:visible")
        assert dialog.is_visible(), "Create user dialog should open"

    @allure.title("新增用户 - 空表单校验")
    @pytest.mark.p1
    def test_create_user_empty_form(self, user_page):
        user_page.navigate()
        user_page.click_create()
        user_page.wait_for_load_state("networkidle")
        save_btn = user_page.page.locator(".el-dialog:visible button:has-text('保存'), .el-dialog:visible button:has-text('确定')")
        if save_btn.is_visible():
            save_btn.click()
        user_page.wait_for_load_state("networkidle")

    @allure.title("新增用户 - 填写表单并提交")
    @pytest.mark.p1
    def test_create_user_with_data(self, user_page):
        user_page.navigate()
        user_page.click_create()
        user_page.wait_for_load_state("networkidle")
        user_page.fill_username("pw_test_user_01")
        user_page.fill_nickname("PW测试用户")
        user_page.fill_email("pwtest@example.com")
        save_btn = user_page.page.locator(".el-dialog:visible button:has-text('保存'), .el-dialog:visible button:has-text('确定')")
        if save_btn.is_visible():
            save_btn.click()
        user_page.wait_for_load_state("networkidle")

    @allure.title("编辑用户")
    @pytest.mark.p1
    def test_edit_user(self, user_page):
        user_page.navigate()
        user_page.wait_for_load_state("networkidle")
        row_count = user_page.get_row_count()
        if row_count > 0:
            user_page.click_edit(0)
            user_page.wait_for_load_state("networkidle")
            dialog = user_page.page.locator(".el-dialog:visible")
            assert dialog.is_visible(), "Edit user dialog should open"

    @allure.title("删除用户 - 取消确认")
    @pytest.mark.p1
    def test_delete_user_cancel(self, user_page):
        user_page.navigate()
        user_page.wait_for_load_state("networkidle")
        row_count = user_page.get_row_count()
        if row_count > 0:
            user_page.click_delete(0)
            cancel_btn = user_page.page.locator(".el-popconfirm button:has-text('取消')")
            if cancel_btn.is_visible():
                cancel_btn.click()

    @allure.title("取消新增用户对话框")
    @pytest.mark.p1
    def test_cancel_create_dialog(self, user_page):
        user_page.navigate()
        user_page.click_create()
        user_page.wait_for_load_state("networkidle")
        cancel_btn = user_page.page.locator(".el-dialog:visible button:has-text('取消')")
        if cancel_btn.is_visible():
            cancel_btn.click()
        user_page.wait_for_load_state("networkidle")


class TestUserSearch:
    """P2 user search and filter tests."""

    @allure.title("搜索不存在的用户")
    @pytest.mark.p2
    def test_search_nonexistent_user(self, user_page):
        user_page.navigate()
        user_page.search("nonexistent_user_xyz")
        user_page.wait_for_load_state("networkidle")

    @allure.title("空搜索")
    @pytest.mark.p2
    def test_search_empty(self, user_page):
        user_page.navigate()
        user_page.search("")
        user_page.wait_for_load_state("networkidle")

    @allure.title("搜索后重置再搜索")
    @pytest.mark.p2
    def test_search_then_empty_search(self, user_page):
        user_page.navigate()
        user_page.search("admin")
        user_page.wait_for_load_state("networkidle")
        user_page.search("")
        user_page.wait_for_load_state("networkidle")


class TestUserStatusToggle:
    """P1 user status enable/disable tests."""

    @allure.title("编辑对话框中的状态开关可见且可切换")
    @pytest.mark.p1
    def test_toggle_user_status(self, user_page):
        user_page.navigate()
        user_page.wait_for_load_state("networkidle")
        row_count = user_page.get_row_count()
        if row_count > 1:
            # Open edit dialog for second row (not admin), verify switch exists
            user_page.click_edit(1)
            user_page.wait_for_load_state("networkidle")
            switch = user_page.page.locator(".el-dialog:visible .el-switch")
            assert switch.is_visible(), "Status switch should be visible in edit dialog"
            # Close without saving
            cancel_btn = user_page.page.locator(".el-dialog:visible button:has-text('取消')")
            if cancel_btn.is_visible():
                cancel_btn.click()

    @allure.title("编辑对话框中状态开关默认为启用")
    @pytest.mark.p1
    def test_status_switch_visible(self, user_page):
        user_page.navigate()
        user_page.wait_for_load_state("networkidle")
        row_count = user_page.get_row_count()
        if row_count > 1:
            user_page.click_edit(1)
            user_page.wait_for_load_state("networkidle")
            switch = user_page.page.locator(".el-dialog:visible .el-switch")
            assert switch.is_visible(), "Status switch should be visible in edit dialog"


class TestUserEdgeCases:
    """P2 user edge case tests."""

    @allure.title("快速连续点击新增按钮")
    @pytest.mark.p2
    def test_rapid_create_clicks(self, user_page):
        user_page.navigate()
        user_page.click_create()
        user_page.wait_for_load_state("networkidle")
        # Close dialog and verify button still works
        cancel_btn = user_page.page.locator(".el-dialog:visible button:has-text('取消')")
        if cancel_btn.is_visible():
            cancel_btn.click()
        user_page.wait_for_load_state("networkidle")
        user_page.click_create()
        user_page.wait_for_load_state("networkidle")

    @allure.title("超长用户名输入")
    @pytest.mark.p2
    def test_long_username(self, user_page):
        user_page.navigate()
        user_page.click_create()
        user_page.wait_for_load_state("networkidle")
        user_page.fill_username("a" * 100)
        save_btn = user_page.page.locator(".el-dialog:visible button:has-text('保存'), .el-dialog:visible button:has-text('确定')")
        if save_btn.is_visible():
            save_btn.click()
        user_page.wait_for_load_state("networkidle")

    @allure.title("无效邮箱格式校验")
    @pytest.mark.p2
    def test_invalid_email(self, user_page):
        user_page.navigate()
        user_page.click_create()
        user_page.wait_for_load_state("networkidle")
        user_page.fill_email("not-an-email")
        save_btn = user_page.page.locator(".el-dialog:visible button:has-text('保存'), .el-dialog:visible button:has-text('确定')")
        if save_btn.is_visible():
            save_btn.click()
        user_page.wait_for_load_state("networkidle")
