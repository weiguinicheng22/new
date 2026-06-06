"""News List Page Object for Playwright tests."""
from playwright.sync_api import Page
from .base_page import BasePage


class NewsListPage(BasePage):
    """Page object for the news list page /news."""

    def __init__(self, page: Page, base_url: str = "http://localhost:5173"):
        super().__init__(page, base_url)

    # ── Locators ──────────────────────────────────────────────────

    @property
    def search_input(self):
        return self.page.locator("input[placeholder*='标题/作者']")

    @property
    def search_button(self):
        return self.page.locator("button:has-text('查询'), button:has-text('搜索'), button:has-text('Search')")

    @property
    def create_button(self):
        return self.page.locator("button:has-text('创建新闻'), button:has-text('新建')")

    @property
    def table_rows(self):
        return self.page.locator(".el-table__body-wrapper tbody tr")

    @property
    def table(self):
        return self.page.locator(".el-table")

    @property
    def pagination(self):
        return self.page.locator(".el-pagination")

    @property
    def category_filter(self):
        return self.page.locator(".el-form-item").filter(has_text="分类").locator(".el-select")

    @property
    def status_filter(self):
        return self.page.locator(".el-form-item").filter(has_text="状态").locator(".el-select")

    # ── Navigation ────────────────────────────────────────────────

    def navigate(self):
        super().navigate("/news")
        self.wait_for_load_state("networkidle")
        return self

    # ── Actions ───────────────────────────────────────────────────

    def search(self, keyword: str):
        """Perform a search by keyword."""
        self.search_input.fill(keyword)
        self.search_button.click()
        self.wait_for_load_state("networkidle")
        return self

    def click_create(self):
        """Click the create new news button."""
        self.create_button.click()
        self.wait_for_load_state("networkidle")
        return self

    def click_edit(self, row_index: int = 0):
        """Click edit on a row."""
        row = self.el_table_row(row_index)
        row.locator("button:has-text('编辑'), button:has-text('Edit')").click()
        self.wait_for_load_state("networkidle")
        return self

    def click_delete(self, row_index: int = 0):
        """Click delete on a row."""
        row = self.el_table_row(row_index)
        # Force click to bypass any overlay issues
        row.locator("button:has-text('删除'), button:has-text('Delete')").click(force=True)
        self.page.wait_for_timeout(800)
        return self

    def click_view(self, row_index: int = 0):
        """Click view on a row."""
        row = self.el_table_row(row_index)
        row.locator("button:has-text('查看'), button:has-text('View')").click()
        self.wait_for_load_state("networkidle")
        return self

    def approve_news(self, row_index: int = 0):
        """Click approve on a news row."""
        row = self.el_table_row(row_index)
        row.locator("button:has-text('通过'), button:has-text('Approve')").click()
        return self

    def reject_news(self, row_index: int = 0):
        """Click reject on a news row."""
        row = self.el_table_row(row_index)
        row.locator("button:has-text('驳回'), button:has-text('Reject')").click()
        return self

    def filter_by_category(self, category_name: str):
        """Filter by category dropdown."""
        self.category_filter.click()
        self.page.locator(".el-select-dropdown__item", has_text=category_name).click()
        self.wait_for_load_state("networkidle")
        return self

    def filter_by_status(self, status_text: str):
        """Filter by status dropdown."""
        self.status_filter.click()
        self.page.locator(".el-select-dropdown__item", has_text=status_text).click()
        self.wait_for_load_state("networkidle")
        return self

    def go_to_page(self, page_num: int):
        """Navigate to a specific page in pagination."""
        self.pagination.locator(f"li.number:text-is('{page_num}')").click()
        self.wait_for_load_state("networkidle")
        return self

    def confirm_delete(self):
        """Confirm the delete popconfirm."""
        self.page.wait_for_selector(".el-popconfirm__action", state="visible", timeout=5000)
        self.page.locator(".el-popconfirm__action button:has-text('Yes'), .el-popconfirm__action button:has-text('确定')").click()

    def cancel_delete(self):
        """Cancel the delete popconfirm."""
        self.page.wait_for_selector(".el-popconfirm__action", state="visible", timeout=5000)
        self.page.locator(".el-popconfirm__action button:has-text('No'), .el-popconfirm__action button:has-text('取消')").click()

    # ── Assertions ────────────────────────────────────────────────

    def assert_news_list_loaded(self):
        """Assert the news list page has loaded."""
        self.assert_url_contains("news")
        self.wait_for_load_state("networkidle")

    def assert_row_count(self, expected: int):
        """Assert the number of rows in the table."""
        self.assert_element_count(".el-table__body-wrapper tbody tr", expected)

    def assert_row_contains_text(self, row_index: int, text: str):
        """Assert a specific row contains text."""
        row = self.el_table_row(row_index)
        assert text in row.text_content(), f"Row {row_index} should contain '{text}'"

    def assert_row_not_contains_text(self, row_index: int, text: str):
        """Assert a specific row does not contain text."""
        row = self.el_table_row(row_index)
        assert text not in row.text_content(), f"Row {row_index} should not contain '{text}'"

    def assert_create_button_visible(self):
        """Assert the create button is visible."""
        self.assert_element_visible(self.create_button)

    def assert_create_button_not_visible(self):
        """Assert the create button is NOT visible (RBAC)."""
        self.assert_element_hidden(self.create_button)

    def assert_no_data(self):
        """Assert the table shows empty state."""
        self.assert_text_visible("暂无数据")

    def get_table_row_count(self) -> int:
        return self.table_rows.count()

    def get_pagination_info(self) -> str:
        return self.pagination.text_content()
