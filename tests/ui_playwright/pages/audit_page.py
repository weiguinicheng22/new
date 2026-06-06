"""Audit Log Page Object for Playwright tests."""
from playwright.sync_api import Page
from .base_page import BasePage


class AuditPage(BasePage):
    """Page object for the audit log page /audit."""

    def __init__(self, page: Page, base_url: str = "http://localhost:5173"):
        super().__init__(page, base_url)

    # ── Locators ──────────────────────────────────────────────────

    @property
    def table_rows(self):
        return self.page.locator(".el-table__body-wrapper tbody tr")

    @property
    def table(self):
        return self.page.locator(".el-table")

    @property
    def module_filter(self):
        return self.page.locator(".el-form-item").filter(has_text="操作模块").locator(".el-select")

    @property
    def username_input(self):
        return self.page.locator("input[placeholder*='用户名']")

    @property
    def search_button(self):
        return self.page.locator("button:has-text('查询')")

    @property
    def pagination(self):
        return self.page.locator(".el-pagination")

    @property
    def detail_buttons(self):
        return self.page.locator("button:has-text('查看')")

    @property
    def detail_popover(self):
        return self.page.locator(".el-popover:visible")

    # ── Navigation ────────────────────────────────────────────────

    def navigate(self):
        super().navigate("/audit")
        self.wait_for_load_state("networkidle")
        return self

    # ── Actions ───────────────────────────────────────────────────

    def filter_by_module(self, module_label: str):
        self.module_filter.click()
        self.page.locator(".el-select-dropdown__item", has_text=module_label).click()
        self.search_button.click()
        self.wait_for_load_state("networkidle")
        return self

    def filter_by_username(self, username: str):
        self.username_input.fill(username)
        self.search_button.click()
        self.wait_for_load_state("networkidle")
        return self

    def view_detail(self, row_index: int = 0):
        row = self.el_table_row(row_index)
        row.locator("button:has-text('查看')").click()
        self.page.wait_for_timeout(500)
        return self

    def go_to_page(self, page_num: int):
        self.pagination.locator(f"li.number:text-is('{page_num}')").click()
        self.wait_for_load_state("networkidle")
        return self

    # ── Assertions ────────────────────────────────────────────────

    def assert_audit_list_loaded(self):
        self.assert_url_contains("audit")
        self.wait_for_load_state("networkidle")

    def assert_table_visible(self):
        assert self.table.is_visible(), "Audit log table should be visible"

    def assert_detail_popover_visible(self):
        assert self.detail_popover.is_visible(), "Detail popover should be visible"

    def assert_row_contains_text(self, row_index: int, text: str):
        row = self.el_table_row(row_index)
        assert text in row.text_content(), f"Row {row_index} should contain '{text}'"

    def get_row_count(self) -> int:
        return self.table_rows.count()

    def get_pagination_info(self) -> str:
        return self.pagination.text_content()
