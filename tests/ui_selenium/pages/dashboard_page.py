"""Dashboard Page Object for Selenium tests."""
from selenium.webdriver.common.by import By
from .base_page import BasePage


class DashboardPage(BasePage):
    """Page object for the Dashboard page."""

    # ── Locators ──────────────────────────────────────────────────

    SIDEBAR_MENU = (By.CSS_SELECTOR, ".el-menu")
    USER_DROPDOWN = (By.CSS_SELECTOR, ".user-info, .avatar, .el-dropdown")
    LOGOUT_BUTTON = (By.XPATH, "//*[contains(., '退出登录') or contains(., '登出')]")
    STAT_CARDS = (By.CSS_SELECTOR, ".stat-card, .el-card")
    CHART_CANVAS = (By.CSS_SELECTOR, "canvas")

    # ── Navigation ────────────────────────────────────────────────

    def navigate(self):
        super().navigate("/dashboard")
        self.wait_for_page_load()
        return self

    def navigate_to(self, menu_text: str):
        menu_item = self.find_by_text(menu_text)
        self.click(menu_item)
        self.wait_for_page_load()
        return self

    # ── Actions ───────────────────────────────────────────────────

    def logout(self):
        dropdown = self.find_clickable(*self.USER_DROPDOWN)
        self.click(dropdown)
        import time
        time.sleep(0.5)
        logout_btn = self.find_clickable(*self.LOGOUT_BUTTON)
        self.click(logout_btn)

    # ── Assertions ────────────────────────────────────────────────

    def assert_dashboard_loaded(self):
        self.assert_url_contains("dashboard")
        self.wait_for_page_load()

    def assert_menu_item_visible(self, text: str):
        self.wait_for_text(text, timeout=5)

    def assert_menu_item_not_visible(self, text: str):
        assert not self.is_visible(By.XPATH, f"//*[contains(., '{text}')]"), \
            f"Menu item '{text}' should NOT be visible"
