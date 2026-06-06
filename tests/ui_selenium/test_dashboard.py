"""Selenium UI tests for Dashboard module (~12 test cases)."""
import pytest
import allure
from selenium.webdriver.common.by import By
from pages.login_page import LoginPage
from pages.dashboard_page import DashboardPage


@pytest.fixture
def login_page(driver, base_url):
    return LoginPage(driver, base_url)


@pytest.fixture
def dashboard_page(driver, base_url):
    return DashboardPage(driver, base_url)


@pytest.fixture(autouse=True)
def authenticated_user(login_page):
    login_page.navigate()
    login_page.login("admin", "admin123")
    login_page.wait_for_url_contains("dashboard")


class TestDashboardCore:
    """P0 dashboard core tests."""

    @allure.title("[Selenium] 仪表盘页面加载")
    @pytest.mark.p0
    @pytest.mark.smoke
    def test_dashboard_loaded(self, dashboard_page):
        dashboard_page.navigate()
        dashboard_page.assert_dashboard_loaded()

    @allure.title("[Selenium] 统计卡片可见")
    @pytest.mark.p0
    def test_stat_cards_visible(self, dashboard_page):
        dashboard_page.navigate()
        cards = dashboard_page.find_elements(*dashboard_page.STAT_CARDS)
        assert len(cards) >= 4, f"Expected 4+ stat cards, got {len(cards)}"

    @allure.title("[Selenium] 图表Canvas渲染")
    @pytest.mark.p0
    def test_charts_visible(self, dashboard_page):
        dashboard_page.navigate()
        canvases = dashboard_page.find_elements(*dashboard_page.CHART_CANVAS)
        assert len(canvases) >= 2, f"Expected 2+ chart canvases, got {len(canvases)}"

    @allure.title("[Selenium] 仪表盘文字可见")
    @pytest.mark.p0
    def test_dashboard_text_visible(self, dashboard_page):
        dashboard_page.navigate()
        for label in ["新闻总数", "今日发布", "待审核", "用户数"]:
            dashboard_page.wait_for_text(label, timeout=5)

    @allure.title("[Selenium] 侧边栏所有菜单可见(admin)")
    @pytest.mark.p0
    def test_all_menus_visible_admin(self, dashboard_page):
        dashboard_page.navigate()
        for menu in ["仪表盘", "新闻管理", "分类管理", "用户管理", "角色管理", "评论管理", "操作日志"]:
            assert dashboard_page.is_visible(By.XPATH,
                f"//*[contains(., '{menu}')]"), f"Admin should see '{menu}'"


class TestDashboardInteraction:
    """P1 dashboard interaction tests."""

    @allure.title("[Selenium] 点击新闻总数卡片跳转新闻列表")
    @pytest.mark.p1
    def test_stat_card_navigates_to_news(self, dashboard_page):
        dashboard_page.navigate()
        cards = dashboard_page.find_elements(*dashboard_page.STAT_CARDS)
        for card in cards:
            if "新闻总数" in card.text:
                card.click()
                break
        dashboard_page.wait_for_url_contains("news", timeout=10)
        assert "/news" in dashboard_page.get_current_url()


class TestDashboardRBAC:
    """P1 dashboard RBAC tests."""

    @allure.title("[Selenium-Editor] 登录后重定向到可访问页面")
    @pytest.mark.p1
    def test_editor_redirected(self, login_page):
        login_page.driver.execute_script("localStorage.clear()")
        login_page.navigate()
        login_page.login("editor", "admin123")
        login_page.wait_for_url_not_contains("/login", timeout=10)
        url = login_page.get_current_url()
        assert "/news" in url or "/dashboard" in url or "/category" in url

    @allure.title("[Selenium-Viewer] 登录后重定向到可访问页面")
    @pytest.mark.p1
    def test_viewer_redirected(self, login_page):
        login_page.driver.execute_script("localStorage.clear()")
        login_page.navigate()
        login_page.login("viewer", "admin123")
        login_page.wait_for_url_not_contains("/login", timeout=10)
        url = login_page.get_current_url()
        assert "/news" in url or "/dashboard" in url or "/category" in url


class TestDashboardEdgeCases:
    """P2 dashboard edge case tests."""

    @allure.title("[Selenium] 仪表盘刷新后数据保留")
    @pytest.mark.p2
    def test_refresh_dashboard(self, dashboard_page):
        dashboard_page.navigate()
        dashboard_page.reload()
        dashboard_page.wait_for_page_load()
        dashboard_page.assert_dashboard_loaded()

    @allure.title("[Selenium] 侧边栏导航到新闻管理")
    @pytest.mark.p2
    def test_sidebar_navigate_to_news(self, dashboard_page):
        dashboard_page.navigate()
        news_menu = dashboard_page.find_visible(By.XPATH,
            "//*[contains(@class, 'el-menu')]//*[contains(., '新闻管理')]")
        dashboard_page.click(news_menu)
        dashboard_page.wait_for_url_contains("news", timeout=10)
        assert "/news" in dashboard_page.get_current_url()
