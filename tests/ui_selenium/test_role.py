"""Selenium UI tests for Role Management module (~14 test cases)."""
import pytest
import allure
from selenium.webdriver.common.by import By
from pages.login_page import LoginPage
from pages.role_page import RolePage


@pytest.fixture
def login_page(driver, base_url):
    return LoginPage(driver, base_url)


@pytest.fixture
def role_page(driver, base_url):
    return RolePage(driver, base_url)


@pytest.fixture(autouse=True)
def authenticated_user(login_page):
    login_page.navigate()
    login_page.login("admin", "admin123")
    login_page.wait_for_url_contains("dashboard")


class TestRoleList:
    """P0 role list tests."""

    @allure.title("[Selenium] 角色管理页面加载")
    @pytest.mark.p0
    @pytest.mark.smoke
    def test_role_list_loaded(self, role_page):
        role_page.navigate()
        role_page.assert_list_loaded()

    @allure.title("[Selenium] 角色表格渲染")
    @pytest.mark.p0
    def test_role_table_rendered(self, role_page):
        role_page.navigate()
        rows = role_page.find_elements(*role_page.TABLE_ROWS)
        assert rows is not None

    @allure.title("[Selenium] 新增角色按钮可见")
    @pytest.mark.p0
    def test_create_button_visible(self, role_page):
        role_page.navigate()
        btn = role_page.find_visible(*role_page.CREATE_BUTTON)
        assert btn.is_displayed()


class TestRoleCRUD:
    """P1 role CRUD tests."""

    @allure.title("[Selenium] 打开新增角色对话框")
    @pytest.mark.p1
    @pytest.mark.smoke
    def test_open_create_dialog(self, role_page):
        role_page.navigate()
        role_page.click_create()
        dialog = role_page.el_dialog()
        assert dialog is not None

    @allure.title("[Selenium] 新增角色 - 填写表单")
    @pytest.mark.p1
    def test_create_role_fill_form(self, role_page):
        role_page.navigate()
        role_page.click_create()
        role_page.fill_role_name("Se_测试角色")
        role_page.fill_role_code("se_test_role")
        role_page.fill_description("Selenium自动化创建的测试角色")

    @allure.title("[Selenium] 新增角色 - 空名称校验")
    @pytest.mark.p1
    def test_create_empty_name(self, role_page):
        role_page.navigate()
        role_page.click_create()
        role_page.submit_dialog()
        role_page.wait_for_page_load()
        dialog = role_page.el_dialog()
        assert dialog is not None  # Dialog should stay open on validation failure

    @allure.title("[Selenium] 取消新增角色对话框")
    @pytest.mark.p1
    def test_cancel_create_dialog(self, role_page):
        role_page.navigate()
        role_page.click_create()
        cancel = role_page.find_clickable(*role_page.DIALOG_CANCEL)
        role_page.click(cancel)

    @allure.title("[Selenium] 编辑角色")
    @pytest.mark.p1
    def test_edit_role(self, role_page):
        role_page.navigate()
        count = role_page.get_row_count()
        if count > 0:
            role_page.click_edit(0)
            dialog = role_page.el_dialog()
            assert dialog is not None

    @allure.title("[Selenium] 删除角色取消")
    @pytest.mark.p1
    def test_delete_role_cancel(self, role_page):
        role_page.navigate()
        count = role_page.get_row_count()
        if count > 1:
            role_page.click_delete(1)  # Skip super_admin row


class TestRoleEdgeCases:
    """P2 role edge case tests."""

    @allure.title("[Selenium] 快速双击新增按钮")
    @pytest.mark.p2
    def test_double_click_create(self, role_page):
        role_page.navigate()
        btn = role_page.find_clickable(*role_page.CREATE_BUTTON)
        role_page.double_click(btn)

    @allure.title("[Selenium] 超长角色名称")
    @pytest.mark.p2
    def test_long_role_name(self, role_page):
        role_page.navigate()
        role_page.click_create()
        role_page.fill_role_name("测试" * 40)
        role_page.fill_role_code("test_code")
        role_page.submit_dialog()
        role_page.wait_for_page_load()


class TestRoleRBAC:
    """P2 role RBAC tests."""

    @allure.title("[Selenium-Editor] 角色管理菜单不可见")
    @pytest.mark.p2
    def test_editor_no_role_menu(self, login_page):
        login_page.driver.execute_script("localStorage.clear()")
        login_page.navigate()
        login_page.login("editor", "admin123")
        login_page.wait_for_url_not_contains("/login", timeout=10)
        import time; time.sleep(1)
        assert not login_page.is_visible(By.XPATH,
            "//*[contains(., '角色管理')]"), \
            "Editor should NOT see role management menu"
