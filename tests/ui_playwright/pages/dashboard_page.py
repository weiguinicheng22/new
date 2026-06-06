"""Dashboard Page Object for Playwright tests."""
from playwright.sync_api import Page
from .base_page import BasePage


class DashboardPage(BasePage):
    """Page object for the Dashboard page /dashboard."""

    def __init__(self, page: Page, base_url: str = "http://localhost:5173"):
        super().__init__(page, base_url)

    # ── Locators ──────────────────────────────────────────────────

    @property
    def stat_cards(self):
        return self.page.locator(".stat-card, .el-card .stat, .dashboard-stat-item")

    @property
    def chart_canvas(self):
        return self.page.locator("canvas")

    @property
    def sidebar_menu(self):
        return self.page.locator(".el-menu, .sidebar-menu, .side-menu")

    @property
    def header_bar(self):
        return self.page.locator(".header, .navbar, .top-bar")

    @property
    def user_dropdown(self):
        return self.page.locator(".user-info, .avatar, .user-dropdown")

    @property
    def logout_button(self):
        return self.page.locator(".el-dropdown-menu__item").filter(has_text="退出登录")

    # ── Navigation ────────────────────────────────────────────────

    def navigate(self):
        super().navigate("/dashboard")
        self.wait_for_load_state("networkidle")
        return self

    def navigate_to(self, menu_text: str):
        """Click a sidebar menu item by text."""
        self.sidebar_menu.locator(f"text={menu_text}").click()
        self.wait_for_load_state("networkidle")
        return self

    # ── Assertions ────────────────────────────────────────────────

    def assert_dashboard_loaded(self):
        """Assert the dashboard page has loaded successfully."""
        self.assert_url_contains("dashboard")
        self.wait_for_load_state("networkidle")

    def assert_stat_cards_count(self, expected_count: int):
        """Assert the number of stat cards on dashboard."""
        self.assert_element_count(".stat-card, .el-card", expected_count)

    def assert_charts_visible(self):
        """Assert ECharts canvases are rendered."""
        self.assert_element_visible("canvas")

    def assert_menu_item_visible(self, text: str):
        """Assert a sidebar menu item is visible."""
        self.assert_text_visible(text)

    def assert_menu_item_not_visible(self, text: str):
        """Assert a sidebar menu item is NOT visible (RBAC)."""
        self.assert_text_not_visible(text)

    # ── Actions ───────────────────────────────────────────────────

    def logout(self):
        """Click the user dropdown and select logout."""
        self.user_dropdown.click()
        # Element Plus teleports dropdown menu to body, wait for it to appear
        self.page.wait_for_selector(".el-dropdown-menu__item", state="visible", timeout=5000)
        self.logout_button.click()
