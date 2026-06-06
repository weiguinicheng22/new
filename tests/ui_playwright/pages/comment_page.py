"""Comment Management Page Object for Playwright tests."""
from playwright.sync_api import Page
from .base_page import BasePage


class CommentPage(BasePage):
    """Page object for the comment management page /comment."""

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
    def status_filter(self):
        return self.page.locator(".el-form-item").filter(has_text="状态").locator(".el-select")

    @property
    def search_button(self):
        return self.page.locator("button:has-text('查询')")

    @property
    def pagination(self):
        return self.page.locator(".el-pagination")

    # ── Navigation ────────────────────────────────────────────────

    def navigate(self):
        super().navigate("/comment")
        self.wait_for_load_state("networkidle")
        return self

    # ── Actions ───────────────────────────────────────────────────

    def filter_by_status(self, status_text: str):
        self.status_filter.click()
        self.page.locator(".el-select-dropdown__item", has_text=status_text).click()
        self.search_button.click()
        self.wait_for_load_state("networkidle")
        return self

    def approve_comment(self, row_index: int = 0):
        row = self.el_table_row(row_index)
        row.locator("button:has-text('通过')").click()
        self.wait_for_load_state("networkidle")
        return self

    def click_delete(self, row_index: int = 0):
        row = self.el_table_row(row_index)
        row.locator("button:has-text('删除')").click()
        return self

    def confirm_delete(self):
        self.page.locator(".el-popconfirm__action button:has-text('确定')").click()
        self.wait_for_load_state("networkidle")

    def cancel_delete(self):
        self.page.locator(".el-popconfirm__action button:has-text('取消')").click()

    def go_to_page(self, page_num: int):
        self.pagination.locator(f"li.number:text-is('{page_num}')").click()
        self.wait_for_load_state("networkidle")
        return self

    # ── Assertions ────────────────────────────────────────────────

    def assert_comment_list_loaded(self):
        self.assert_url_contains("comment")
        self.wait_for_load_state("networkidle")

    def assert_table_visible(self):
        assert self.table.is_visible(), "Comment table should be visible"

    def assert_row_contains_text(self, row_index: int, text: str):
        row = self.el_table_row(row_index)
        assert text in row.text_content(), f"Row {row_index} should contain '{text}'"

    def get_row_count(self) -> int:
        return self.table_rows.count()

    def get_pagination_info(self) -> str:
        return self.pagination.text_content()
