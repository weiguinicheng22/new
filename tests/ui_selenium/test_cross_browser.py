"""Selenium UI tests for Cross-Browser compatibility (~8 test cases)."""
import pytest
import allure
from selenium.webdriver.common.by import By
from pages.login_page import LoginPage
from pages.dashboard_page import DashboardPage
from pages.news_page import NewsPage


@pytest.fixture
def login_page(driver, base_url):
    return LoginPage(driver, base_url)


@pytest.fixture
def dashboard_page(driver, base_url):
    return DashboardPage(driver, base_url)


@pytest.fixture
def news_page(driver, base_url):
    return NewsPage(driver, base_url)


class TestCrossBrowserLogin:
    """Cross-browser login tests — run against all configured browsers."""

    @allure.title("[CrossBrowser] 登录页加载正常")
    @pytest.mark.p0
    @pytest.mark.smoke
    def test_login_page_loads(self, login_page, browser_name):
        allure.dynamic.tag(browser_name)
        login_page.navigate()
        assert "/login" in login_page.get_current_url()

    @allure.title("[CrossBrowser] 登录表单元素可见")
    @pytest.mark.p0
    def test_login_form_elements(self, login_page, browser_name):
        allure.dynamic.tag(browser_name)
        login_page.navigate()
        assert login_page.find_visible(*login_page.USERNAME_INPUT).is_displayed()
        assert login_page.find_visible(*login_page.PASSWORD_INPUT).is_displayed()
        assert login_page.find_visible(*login_page.LOGIN_BUTTON).is_displayed()


class TestCrossBrowserNews:
    """Cross-browser news page tests."""

    @pytest.fixture(autouse=True)
    def authenticated_user(self, login_page):
        login_page.navigate()
        login_page.login("admin", "admin123")
        login_page.wait_for_url_contains("dashboard")

    @allure.title("[CrossBrowser] 新闻列表页加载")
    @pytest.mark.p1
    def test_news_list_loads(self, news_page, browser_name):
        allure.dynamic.tag(browser_name)
        news_page.navigate_to_list()
        news_page.assert_news_list_loaded()

    @allure.title("[CrossBrowser] 新闻创建页加载")
    @pytest.mark.p1
    def test_news_create_loads(self, news_page, browser_name):
        allure.dynamic.tag(browser_name)
        news_page.navigate_to_create()
        news_page.assert_on_create_page()


class TestCrossBrowserResponsiveLayout:
    """Cross-browser layout and rendering tests."""

    @pytest.fixture(autouse=True)
    def authenticated_user(self, login_page):
        login_page.navigate()
        login_page.login("admin", "admin123")
        login_page.wait_for_url_contains("dashboard")

    @allure.title("[CrossBrowser] Dashboard布局渲染")
    @pytest.mark.p1
    def test_dashboard_layout(self, dashboard_page, browser_name):
        allure.dynamic.tag(browser_name)
        dashboard_page.navigate()
        dashboard_page.assert_dashboard_loaded()
        # Sidebar should be visible
        assert dashboard_page.is_visible(*dashboard_page.SIDEBAR_MENU), \
            f"Sidebar should be visible in {browser_name}"

    @allure.title("[CrossBrowser] Element Plus表格渲染")
    @pytest.mark.p2
    def test_table_rendering(self, news_page, browser_name):
        allure.dynamic.tag(browser_name)
        news_page.navigate_to_list()
        assert news_page.is_visible(*news_page.TABLE_ROWS) or \
            news_page.is_visible(By.XPATH, "//*[contains(., '暂无数据')]"), \
            f"Table or empty state should be visible in {browser_name}"

    @allure.title("[CrossBrowser] 侧边栏导航渲染")
    @pytest.mark.p2
    def test_sidebar_rendering(self, dashboard_page, browser_name):
        allure.dynamic.tag(browser_name)
        dashboard_page.navigate()
        sidebar = dashboard_page.find_visible(*dashboard_page.SIDEBAR_MENU)
        assert sidebar.is_displayed(), \
            f"Sidebar should be visible in {browser_name}"

