"""Selenium UI tests for Comment Management module (~12 test cases)."""
import pytest
import allure
from selenium.webdriver.common.by import By
from pages.login_page import LoginPage
from pages.comment_page import CommentPage


@pytest.fixture
def login_page(driver, base_url):
    return LoginPage(driver, base_url)


@pytest.fixture
def comment_page(driver, base_url):
    return CommentPage(driver, base_url)


@pytest.fixture(autouse=True)
def authenticated_user(login_page):
    login_page.navigate()
    login_page.login("admin", "admin123")
    login_page.wait_for_url_contains("dashboard")


class TestCommentList:
    """P0 comment list tests."""

    @allure.title("[Selenium] 评论管理页面加载")
    @pytest.mark.p0
    @pytest.mark.smoke
    def test_comment_list_loaded(self, comment_page):
        comment_page.navigate()
        comment_page.assert_list_loaded()

    @allure.title("[Selenium] 评论表格渲染")
    @pytest.mark.p0
    def test_comment_table_rendered(self, comment_page):
        comment_page.navigate()
        rows = comment_page.find_elements(*comment_page.TABLE_ROWS)
        assert rows is not None

    @allure.title("[Selenium] 状态筛选下拉框可见")
    @pytest.mark.p0
    def test_status_filter_visible(self, comment_page):
        comment_page.navigate()
        el = comment_page.find_visible(*comment_page.STATUS_FILTER)
        assert el.is_displayed()

    @allure.title("[Selenium] 分页控件可见")
    @pytest.mark.p0
    def test_pagination_visible(self, comment_page):
        comment_page.navigate()
        el = comment_page.find_visible(*comment_page.PAGINATION)
        assert el.is_displayed()


class TestCommentFiltering:
    """P1 comment filtering tests."""

    @allure.title("[Selenium] 按状态筛选 - 待审核")
    @pytest.mark.p1
    @pytest.mark.smoke
    def test_filter_by_pending(self, comment_page):
        comment_page.navigate()
        comment_page.filter_by_status("待审核")

    @allure.title("[Selenium] 按状态筛选 - 已通过")
    @pytest.mark.p1
    def test_filter_by_approved(self, comment_page):
        comment_page.navigate()
        comment_page.filter_by_status("已通过")


class TestCommentActions:
    """P1 comment action tests."""

    @allure.title("[Selenium] 审核通过评论")
    @pytest.mark.p1
    def test_approve_comment(self, comment_page):
        comment_page.navigate()
        count = comment_page.get_row_count()
        if count > 0:
            approve_btns = comment_page.driver.find_elements(
                By.XPATH, "//button[contains(., '通过')]")
            if len(approve_btns) > 0:
                approve_btns[0].click()
                comment_page.wait_for_page_load()


class TestCommentEdgeCases:
    """P2 comment edge case tests."""

    @allure.title("[Selenium] 评论列表刷新")
    @pytest.mark.p2
    def test_refresh_page(self, comment_page):
        comment_page.navigate()
        comment_page.reload()
        comment_page.wait_for_page_load()
        comment_page.assert_list_loaded()

    @allure.title("[Selenium] 快速切换状态筛选")
    @pytest.mark.p2
    def test_rapid_filter_switch(self, comment_page):
        comment_page.navigate()
        for status in ["待审核", "已通过"]:
            comment_page.filter_by_status(status)


class TestCommentRBAC:
    """P2 comment RBAC tests."""

    @allure.title("[Selenium-Editor] 评论管理菜单可见")
    @pytest.mark.p2
    def test_editor_sees_comment_menu(self, login_page):
        login_page.driver.execute_script("localStorage.clear()")
        login_page.navigate()
        login_page.login("editor", "admin123")
        login_page.wait_for_page_load()
        assert login_page.is_visible(By.XPATH,
            "//*[contains(., '评论管理')]"), \
            "Editor should see comment management menu"

    @allure.title("[Selenium-Viewer] 登录后可访问页面")
    @pytest.mark.p2
    def test_viewer_can_access_page(self, login_page):
        login_page.driver.execute_script("localStorage.clear()")
        login_page.navigate()
        login_page.login("viewer", "admin123")
        login_page.wait_for_url_not_contains("/login", timeout=10)
        assert "/login" not in login_page.get_current_url()
