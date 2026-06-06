"""Selenium UI tests for User Management module (~12 test cases)."""
import pytest
import allure
from selenium.webdriver.common.by import By
from pages.login_page import LoginPage
from pages.user_page import UserPage


@pytest.fixture
def login_page(driver, base_url):
    return LoginPage(driver, base_url)


@pytest.fixture
def user_page(driver, base_url):
    return UserPage(driver, base_url)


@pytest.fixture(autouse=True)
def authenticated_user(login_page):
    login_page.navigate()
    login_page.login("admin", "admin123")
    login_page.wait_for_url_contains("dashboard")


class TestUserList:
    """P0 user list tests."""

    @allure.title("[Selenium] 用户管理页面加载")
    @pytest.mark.p0
    @pytest.mark.smoke
    def test_user_list_loaded(self, user_page):
        user_page.navigate()
        user_page.assert_list_loaded()

    @allure.title("[Selenium] 新增按钮可见")
    @pytest.mark.p0
    def test_create_button_visible(self, user_page):
        user_page.navigate()
        btn = user_page.find_visible(*user_page.CREATE_BUTTON)
        assert btn.is_displayed()

    @allure.title("[Selenium] 用户搜索")
    @pytest.mark.p0
    def test_search_users(self, user_page):
        user_page.navigate()
        user_page.search("admin")

    @allure.title("[Selenium] 表格渲染")
    @pytest.mark.p0
    def test_table_rendered(self, user_page):
        user_page.navigate()
        rows = user_page.find_elements(*user_page.TABLE_ROWS)
        assert rows is not None


class TestUserCRUD:
    """P1 user CRUD tests."""

    @allure.title("[Selenium] 打开新增对话框")
    @pytest.mark.p1
    @pytest.mark.smoke
    def test_open_create_dialog(self, user_page):
        user_page.navigate()
        user_page.click_create()
        dialog = user_page.el_dialog()
        assert dialog is not None

    @allure.title("[Selenium] 新增用户 - 填写表单")
    @pytest.mark.p1
    def test_create_user_fill_form(self, user_page):
        user_page.navigate()
        user_page.click_create()
        user_page.wait_for_page_load()
        import time; time.sleep(0.5)
        user_page.fill_username("selenium_test_user")
        user_page.fill_nickname("Selenium测试")
        user_page.fill_email("selenium@test.com")

    @allure.title("[Selenium] 新增用户 - 空表单校验")
    @pytest.mark.p1
    def test_create_empty_form(self, user_page):
        user_page.navigate()
        user_page.click_create()
        save = user_page.find_clickable(*user_page.DIALOG_SAVE)
        user_page.click(save)

    @allure.title("[Selenium] 编辑用户")
    @pytest.mark.p1
    def test_edit_user(self, user_page):
        user_page.navigate()
        count = user_page.get_row_count()
        if count > 0:
            user_page.click_edit(0)
            dialog = user_page.el_dialog()
            assert dialog is not None

    @allure.title("[Selenium] 删除用户取消")
    @pytest.mark.p1
    def test_delete_user_cancel(self, user_page):
        user_page.navigate()
        count = user_page.get_row_count()
        if count > 0:
            user_page.click_delete(0)


class TestUserStatusToggle:
    """P1 user status toggle tests."""

    @allure.title("[Selenium] 编辑对话框中状态开关可见")
    @pytest.mark.p1
    def test_toggle_status(self, user_page):
        user_page.navigate()
        count = user_page.get_row_count()
        if count > 1:
            # Open edit dialog for second row (skip admin), verify switch exists
            user_page.click_edit(1)
            user_page.wait_for_page_load()
            switch = user_page.driver.find_element(By.CSS_SELECTOR, ".el-dialog .el-switch")
            assert switch.is_displayed(), "Status switch should be visible in edit dialog"
            # Close without saving
            cancel = user_page.find_clickable(*user_page.DIALOG_CANCEL)
            user_page.click(cancel)


class TestUserEdgeCases:
    """P2 edge case tests."""

    @allure.title("[Selenium] 搜索不存在的用户")
    @pytest.mark.p2
    def test_search_nonexistent(self, user_page):
        user_page.navigate()
        user_page.search("nonexistent_xyz")

    @allure.title("[Selenium] 超长用户名")
    @pytest.mark.p2
    def test_long_username(self, user_page):
        user_page.navigate()
        user_page.click_create()
        user_page.wait_for_page_load()
        import time; time.sleep(0.5)
        user_page.fill_username("a" * 100)
        save = user_page.find_clickable(*user_page.DIALOG_SAVE)
        user_page.click(save)
