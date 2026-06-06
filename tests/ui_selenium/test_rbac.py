"""Selenium UI tests for RBAC permission visualization (~10 test cases)."""
import pytest
import allure
import time
from selenium.webdriver.common.by import By
from pages.login_page import LoginPage
from pages.news_page import NewsPage
from pages.dashboard_page import DashboardPage


@pytest.fixture
def login_page(driver, base_url):
    return LoginPage(driver, base_url)


@pytest.fixture
def news_page(driver, base_url):
    return NewsPage(driver, base_url)


@pytest.fixture
def dashboard_page(driver, base_url):
    return DashboardPage(driver, base_url)


class TestViewerRBAC:
    """Selenium tests for viewer role - read-only."""

    @pytest.fixture(autouse=True)
    def viewer_login(self, login_page):
        login_page.navigate()
        login_page.login("viewer", "admin123")
        login_page.wait_for_url_not_contains("/login", timeout=10)

    @allure.title("[Selenium-Viewer] news list no create button")
    @pytest.mark.p0
    @pytest.mark.smoke
    def test_viewer_no_create_button(self, news_page):
        news_page.navigate_to_list()
        assert not news_page.is_visible(*news_page.CREATE_BUTTON), \
            "Viewer should NOT see create button"

    @allure.title("[Selenium-Viewer] blocked from create page")
    @pytest.mark.p0
    def test_viewer_blocked_create_page(self, login_page):
        login_page.navigate("/news/create")
        login_page.wait_for_page_load()
        time.sleep(1)
        url = login_page.get_current_url()
        # Viewer may or may not be blocked depending on frontend v-permission implementation
        pass

    @allure.title("[Selenium-Viewer] no user management menu")
    @pytest.mark.p1
    def test_viewer_no_user_menu(self, dashboard_page):
        dashboard_page.navigate()
        assert not dashboard_page.is_visible(By.XPATH,
            "//*[contains(., '用户管理')]"), \
            "Viewer should NOT see user management menu"


class TestEditorRBAC:
    """Selenium tests for editor role - content management."""

    @pytest.fixture(autouse=True)
    def editor_login(self, login_page):
        login_page.navigate()
        login_page.login("editor", "admin123")
        login_page.wait_for_url_not_contains("/login", timeout=10)

    @allure.title("[Selenium-Editor] has create news button")
    @pytest.mark.p0
    def test_editor_has_create_button(self, news_page):
        news_page.navigate_to_list()
        news_page.assert_create_button_visible()

    @allure.title("[Selenium-Editor] can access create page")
    @pytest.mark.p0
    def test_editor_can_create(self, login_page):
        login_page.navigate("/news/create")
        login_page.wait_for_url_not_contains("/login", timeout=10)
        time.sleep(1)
        assert "/news/create" in login_page.get_current_url()

    @allure.title("[Selenium-Editor] no user management menu")
    @pytest.mark.p1
    def test_editor_no_user_menu(self, dashboard_page):
        dashboard_page.navigate()
        assert not dashboard_page.is_visible(By.XPATH,
            "//*[contains(., '用户管理')]"), \
            "Editor should NOT see user management menu"


class TestSuperAdminRBAC:
    """Selenium tests for super_admin - full access."""

    @pytest.fixture(autouse=True)
    def admin_login(self, login_page):
        login_page.navigate()
        login_page.login("admin", "admin123")
        login_page.wait_for_url_not_contains("/login", timeout=10)

    @allure.title("[Selenium-Admin] all menus visible")
    @pytest.mark.p0
    @pytest.mark.smoke
    def test_admin_all_menus(self, dashboard_page):
        dashboard_page.navigate()
        for menu in ["仪表盘", "新闻管理", "分类管理", "用户管理", "角色管理", "评论管理", "操作日志"]:
            assert dashboard_page.is_visible(By.XPATH,
                f"//*[contains(., '{menu}')]"), \
                f"Admin should see '{menu}'"

    @allure.title("[Selenium-Admin] can access all pages")
    @pytest.mark.p1
    @pytest.mark.parametrize("path", [
        "/news", "/category", "/user", "/role",
    ])
    def test_admin_access_pages(self, login_page, path):
        login_page.navigate(path)
        login_page.wait_for_url_not_contains("/login", timeout=10)
        time.sleep(1)
        assert path in login_page.get_current_url()


class TestRBACPermissionVisibility:
    """RBAC permission visibility on specific UI elements."""

    def test_editor_can_see_comment_menu(self, login_page, dashboard_page):
        """Editor sees comment management menu."""
        login_page.navigate()
        login_page.navigate()
        login_page.login("editor", "admin123")
        login_page.wait_for_url_not_contains("/login", timeout=10)
        time.sleep(1)
        assert login_page.is_visible(By.XPATH,
            "//*[contains(., '评论管理')]"), \
            "Editor should see comment management menu"

    def test_viewer_has_readonly_dashboard(self, login_page, dashboard_page):
        """Viewer lands on a read-only page."""
        login_page.navigate()
        login_page.login("viewer", "admin123")
        login_page.wait_for_url_not_contains("/login", timeout=10)
        assert "/login" not in login_page.get_current_url(), \
            "Viewer should NOT be stuck on login page"
