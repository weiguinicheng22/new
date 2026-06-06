"""News Detail Page Object for Playwright tests."""
from playwright.sync_api import Page
from .base_page import BasePage


class NewsDetailPage(BasePage):
    """Page object for news detail page /news/:id."""

    def __init__(self, page: Page, base_url: str = "http://localhost:5173"):
        super().__init__(page, base_url)

    # ── Locators ──────────────────────────────────────────────────

    @property
    def title(self):
        return self.page.locator(".news-title, h1, .detail-title")

    @property
    def content(self):
        return self.page.locator(".news-content, .detail-content, .ql-editor")

    @property
    def status_tag(self):
        return self.page.locator(".el-tag, .status-tag")

    @property
    def approve_button(self):
        return self.page.locator("button:has-text('通过'), button:has-text('Approve'), button:has-text('审核通过')")

    @property
    def reject_button(self):
        return self.page.locator("button:has-text('驳回'), button:has-text('Reject'), button:has-text('审核驳回')")

    @property
    def back_button(self):
        return self.page.locator("button:has-text('返回'), button:has-text('Back')")

    # ── Navigation ────────────────────────────────────────────────

    def navigate(self, news_id: int):
        super().navigate(f"/news/{news_id}")
        self.wait_for_load_state("networkidle")
        return self

    # ── Actions ───────────────────────────────────────────────────

    def approve(self):
        self.approve_button.click()
        return self

    def reject(self, reason: str = ""):
        self.reject_button.click()
        if reason:
            self.page.locator("textarea, input[placeholder*='理由']").fill(reason)
            self.page.locator("button:has-text('确定')").click()
        return self

    def go_back(self):
        self.back_button.click()
        return self

    # ── Assertions ────────────────────────────────────────────────

    def assert_title_contains(self, text: str):
        self.assert_has_text(self.title, text)

    def assert_status(self, expected: str):
        self.assert_has_text(self.status_tag, expected)

    def assert_detail_loaded(self):
        self.wait_for_load_state("networkidle")
