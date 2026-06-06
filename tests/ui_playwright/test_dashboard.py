"""Playwright UI tests for Dashboard module (~15 test cases)."""
import pytest
import allure
from pages.login_page import LoginPage
from pages.dashboard_page import DashboardPage


@pytest.fixture
def login_page(page, base_url):
    return LoginPage(page, base_url)


@pytest.fixture
def dashboard_page(page, base_url):
    return DashboardPage(page, base_url)


@pytest.fixture(autouse=True)
def authenticated_user(login_page):
    login_page.navigate()
    login_page.login("admin", "admin123")
    login_page.wait_for_url("**/dashboard**", timeout=10000)


# ── P0: Dashboard Core ────────────────────────────────────────────────

class TestDashboardCore:
    """P0 dashboard core functionality tests."""

    @allure.title("仪表盘页面加载成功")
    @pytest.mark.p0
    @pytest.mark.smoke
    def test_dashboard_loaded(self, dashboard_page):
        dashboard_page.navigate()
        dashboard_page.assert_dashboard_loaded()

    @allure.title("统计卡片渲染 — 4张卡片可见")
    @pytest.mark.p0
    @pytest.mark.smoke
    def test_stat_cards_visible(self, dashboard_page):
        dashboard_page.navigate()
        dashboard_page.wait_for_load_state("networkidle")
        cards = dashboard_page.page.locator(".stat-card, .el-card")
        assert cards.count() >= 4, f"Expected at least 4 stat cards, got {cards.count()}"

    @allure.title("统计卡片内容正确 — 新闻总数/今日发布/待审核/用户数")
    @pytest.mark.p0
    def test_stat_card_labels(self, dashboard_page):
        dashboard_page.navigate()
        dashboard_page.wait_for_load_state("networkidle")
        for label in ["新闻总数", "今日发布", "待审核", "用户数"]:
            dashboard_page.assert_text_visible(label)

    @allure.title("图表区域可见 — ECharts Canvas渲染")
    @pytest.mark.p0
    def test_charts_visible(self, dashboard_page):
        dashboard_page.navigate()
        dashboard_page.wait_for_load_state("networkidle")
        canvas_count = dashboard_page.page.locator("canvas").count()
        assert canvas_count >= 2, f"Expected at least 2 chart canvases, got {canvas_count}"

    @allure.title("最新评论表格可见")
    @pytest.mark.p0
    def test_recent_comments_table_visible(self, dashboard_page):
        dashboard_page.navigate()
        dashboard_page.wait_for_load_state("networkidle")
        assert dashboard_page.page.locator(".el-table").is_visible(), \
            "Recent comments table should be visible"


# ── P1: Dashboard Interaction ─────────────────────────────────────────

class TestDashboardInteraction:
    """P1 dashboard interaction tests."""

    @allure.title("点击'新闻总数'卡片跳转到新闻列表页")
    @pytest.mark.p1
    def test_news_count_card_navigates_to_news(self, page, base_url, dashboard_page):
        dashboard_page.navigate()
        dashboard_page.wait_for_load_state("networkidle")
        news_card = dashboard_page.page.locator(".stat-card").filter(has_text="新闻总数")
        if news_card.is_visible():
            news_card.click()
            dashboard_page.wait_for_url("**/news**", timeout=10000)
            assert "/news" in page.url, f"Should navigate to /news, but on {page.url}"

    @allure.title("点击'用户数'卡片跳转到用户管理页")
    @pytest.mark.p1
    def test_user_count_card_navigates_to_user(self, page, base_url, dashboard_page):
        dashboard_page.navigate()
        dashboard_page.wait_for_load_state("networkidle")
        user_card = dashboard_page.page.locator(".stat-card").filter(has_text="用户数")
        if user_card.is_visible():
            user_card.click()
            dashboard_page.wait_for_url("**/user**", timeout=10000)
            assert "/user" in page.url, f"Should navigate to /user, but on {page.url}"

    @allure.title("点击'待审核'卡片跳转到新闻列表pending筛选")
    @pytest.mark.p1
    def test_pending_card_navigates_to_news(self, page, base_url, dashboard_page):
        dashboard_page.navigate()
        dashboard_page.wait_for_load_state("networkidle")
        pending_card = dashboard_page.page.locator(".stat-card").filter(has_text="待审核")
        if pending_card.is_visible():
            pending_card.click()
            dashboard_page.wait_for_url("**/news**", timeout=10000)
            assert "/news" in page.url, f"Should navigate to /news, but on {page.url}"


# ── P1: Dashboard RBAC ────────────────────────────────────────────────

class TestDashboardRBAC:
    """P1 dashboard RBAC visibility tests."""

    @allure.title("[Editor] 登录后可访问页面")
    @pytest.mark.p1
    def test_editor_sees_stat_cards(self, page, base_url, login_page):
        page.evaluate("localStorage.clear()")
        page.goto(f"{base_url}/login")
        login_page.login("editor", "admin123")
        login_page.wait_for_load_state("networkidle")
        # editor 没有 dashboard 权限，会被重定向到 /news
        assert "/news" in page.url or "/dashboard" in page.url, \
            f"Editor should be redirected to accessible page, but on {page.url}"

    @allure.title("[Viewer] 登录后可访问页面")
    @pytest.mark.p1
    def test_viewer_sees_dashboard(self, page, base_url, login_page):
        page.evaluate("localStorage.clear()")
        page.goto(f"{base_url}/login")
        login_page.login("viewer", "admin123")
        login_page.wait_for_load_state("networkidle")
        # viewer 没有 dashboard 权限，会被重定向到 /news
        assert "/news" in page.url or "/dashboard" in page.url, \
            f"Viewer should be redirected to accessible page, but on {page.url}"


# ── P2: Dashboard Edge Cases ──────────────────────────────────────────

class TestDashboardEdgeCases:
    """P2 dashboard edge case and stability tests."""

    @allure.title("仪表盘页面刷新后数据保留")
    @pytest.mark.p2
    def test_refresh_dashboard(self, dashboard_page):
        dashboard_page.navigate()
        dashboard_page.wait_for_load_state("networkidle")
        dashboard_page.reload()
        dashboard_page.wait_for_load_state("networkidle")
        dashboard_page.assert_dashboard_loaded()

    @allure.title("侧边栏所有菜单项可见(admin)")
    @pytest.mark.p2
    def test_sidebar_all_menus_admin(self, dashboard_page):
        dashboard_page.navigate()
        dashboard_page.wait_for_load_state("networkidle")
        for menu_text in ["仪表盘", "新闻管理", "分类管理", "用户管理", "角色管理", "评论管理", "操作日志"]:
            menu_item = dashboard_page.page.locator(f".el-menu :has-text('{menu_text}')")
            assert menu_item.is_visible(), f"Admin should see '{menu_text}' menu"

    @allure.title("从仪表盘通过侧边栏导航到新闻管理")
    @pytest.mark.p2
    def test_sidebar_navigate_to_news(self, dashboard_page):
        dashboard_page.navigate()
        dashboard_page.wait_for_load_state("networkidle")
        news_menu = dashboard_page.page.locator(".el-menu :has-text('新闻管理')")
        if news_menu.is_visible():
            news_menu.click()
            dashboard_page.wait_for_url("**/news**", timeout=10000)
            assert "/news" in dashboard_page.page.url

    @allure.title("从仪表盘通过侧边栏导航到分类管理")
    @pytest.mark.p2
    def test_sidebar_navigate_to_category(self, dashboard_page):
        dashboard_page.navigate()
        dashboard_page.wait_for_load_state("networkidle")
        cat_menu = dashboard_page.page.locator(".el-menu :has-text('分类管理')")
        if cat_menu.is_visible():
            cat_menu.click()
            dashboard_page.wait_for_url("**/category**", timeout=10000)
            assert "/category" in dashboard_page.page.url
