"""Category Page Object for Playwright tests."""
from playwright.sync_api import Page
from .base_page import BasePage


class CategoryPage(BasePage):
    """Page object for the category management page /category."""

    def __init__(self, page: Page, base_url: str = "http://localhost:5173"):
        super().__init__(page, base_url)

    # ── Locators ──────────────────────────────────────────────────

    @property
    def create_button(self):
        return self.page.locator("button:has-text('新增分类'), button:has-text('新建'), button:has-text('创建'), button:has-text('New')")

    @property
    def table_rows(self):
        return self.page.locator(".el-table__body-wrapper tbody tr")

    @property
    def name_input(self):
        return self.page.locator("input[placeholder*='名称'], input[placeholder*='Name']")

    @property
    def description_input(self):
        return self.page.locator("input[placeholder*='描述'], textarea[placeholder*='描述'], input[placeholder*='Description']")

    @property
    def sort_input(self):
        return self.page.locator("input[placeholder*='排序'], input[placeholder*='Sort']")

    @property
    def submit_button(self):
        return self.page.locator(".el-dialog:visible button:has-text('确定'), .el-dialog:visible button:has-text('保存')")

    # ── Navigation ────────────────────────────────────────────────

    def navigate(self):
        super().navigate("/category")
        self.wait_for_load_state("networkidle")
        return self

    # ── Actions ───────────────────────────────────────────────────

    def click_create(self):
        self.create_button.click()
        return self

    def fill_name(self, name: str):
        self.name_input.fill(name)
        return self

    def fill_description(self, desc: str):
        self.description_input.fill(desc)
        return self

    def fill_sort_order(self, order: int):
        self.sort_input.fill(str(order))
        return self

    def submit(self):
        self.submit_button.click()
        return self

    def click_edit(self, row_index: int = 0):
        row = self.el_table_row(row_index)
        row.locator("button:has-text('编辑'), button:has-text('Edit')").click()
        return self

    def click_delete(self, row_index: int = 0):
        row = self.el_table_row(row_index)
        row.locator("button:has-text('删除'), button:has-text('Delete')").click()
        return self

    def confirm_delete(self):
        self.el_message_box().locator("button:has-text('确定')").click()

    # ── Assertions ────────────────────────────────────────────────

    def assert_category_list_loaded(self):
        self.assert_url_contains("category")
        self.wait_for_load_state("networkidle")

    def assert_row_count(self, expected: int):
        self.assert_element_count(".el-table__body-wrapper tbody tr", expected)

    def assert_row_contains_text(self, row_index: int, text: str):
        row = self.el_table_row(row_index)
        assert text in row.text_content(), f"Row {row_index} should contain '{text}'"

    def get_row_count(self) -> int:
        return self.table_rows.count()
