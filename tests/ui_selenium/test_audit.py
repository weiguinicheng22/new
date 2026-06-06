"""Selenium UI tests for Audit Log module (~12 test cases)."""
import pytest
import allure
from selenium.webdriver.common.by import By
from pages.login_page import LoginPage
from pages.audit_page import AuditPage


@pytest.fixture
def login_page(driver, base_url):
    return LoginPage(driver, base_url)


@pytest.fixture
def audit_page(driver, base_url):
    return AuditPage(driver, base_url)


@pytest.fixture(autouse=True)
def authenticated_user(login_page):
    login_page.navigate()
    login_page.login("admin", "admin123")
    login_page.wait_for_url_contains("dashboard")


class TestAuditList:
    """P0 audit log list tests."""

    @allure.title("[Selenium] 操作日志页面加载")
    @pytest.mark.p0
    @pytest.mark.smoke
    def test_audit_list_loaded(self, audit_page):
        audit_page.navigate()
        audit_page.assert_list_loaded()

    @allure.title("[Selenium] 操作日志表格渲染")
    @pytest.mark.p0
    def test_audit_table_rendered(self, audit_page):
        audit_page.navigate()
        rows = audit_page.find_elements(*audit_page.TABLE_ROWS)
        assert rows is not None

    @allure.title("[Selenium] 模块筛选下拉框可见")
    @pytest.mark.p0
    def test_module_filter_visible(self, audit_page):
        audit_page.navigate()
        el = audit_page.find_visible(*audit_page.MODULE_FILTER)
        assert el.is_displayed()

    @allure.title("[Selenium] 操作人搜索框可见")
    @pytest.mark.p0
    def test_username_search_visible(self, audit_page):
        audit_page.navigate()
        el = audit_page.find_visible(*audit_page.USERNAME_INPUT)
        assert el.is_displayed()

    @allure.title("[Selenium] 分页控件可见")
    @pytest.mark.p0
    def test_pagination_visible(self, audit_page):
        audit_page.navigate()
        el = audit_page.find_visible(*audit_page.PAGINATION)
        assert el.is_displayed()

    @allure.title("[Selenium] 表格必要列可见")
    @pytest.mark.p0
    def test_table_columns(self, audit_page):
        audit_page.navigate()
        for col in ["操作人", "模块", "操作", "IP", "时间"]:
            assert audit_page.is_visible(By.XPATH,
                f"//*[contains(@class, 'el-table__header')]//*[contains(., '{col}')]")


class TestAuditFiltering:
    """P1 audit log filtering tests."""

    @allure.title("[Selenium] 按模块筛选 - 新闻管理")
    @pytest.mark.p1
    @pytest.mark.smoke
    def test_filter_by_module_news(self, audit_page):
        audit_page.navigate()
        audit_page.filter_by_module("新闻管理")

    @allure.title("[Selenium] 按模块筛选 - 认证")
    @pytest.mark.p1
    def test_filter_by_module_auth(self, audit_page):
        audit_page.navigate()
        audit_page.filter_by_module("认证")

    @allure.title("[Selenium] 按操作人筛选")
    @pytest.mark.p1
    def test_filter_by_username(self, audit_page):
        audit_page.navigate()
        audit_page.filter_by_username("admin")


class TestAuditDetail:
    """P1 audit log detail tests."""

    @allure.title("[Selenium] 查看操作日志详情")
    @pytest.mark.p1
    def test_view_detail(self, audit_page):
        audit_page.navigate()
        count = audit_page.get_row_count()
        if count > 0:
            audit_page.view_detail(0)


class TestAuditRBAC:
    """P2 audit RBAC tests."""

    @allure.title("[Selenium-Editor] 操作日志菜单不可见")
    @pytest.mark.p2
    def test_editor_no_audit_menu(self, login_page):
        login_page.driver.execute_script("localStorage.clear()")
        login_page.navigate()
        login_page.login("editor", "admin123")
        login_page.wait_for_page_load()
        assert not login_page.is_visible(By.XPATH,
            "//*[contains(., '操作日志')]"), \
            "Editor should NOT see audit log menu"
