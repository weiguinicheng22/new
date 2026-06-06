"""News Page Object for Selenium tests."""
from selenium.webdriver.common.by import By
from .base_page import BasePage


class NewsPage(BasePage):
    """Page object for news list/create/detail pages."""

    # ── List Locators ─────────────────────────────────────────────

    SEARCH_INPUT = (By.CSS_SELECTOR, "input[placeholder*='标题/作者']")
    SEARCH_BUTTON = (By.XPATH, "//button[contains(., '查询')]")
    RESET_BUTTON = (By.XPATH, "//button[contains(., '重置')]")
    CREATE_BUTTON = (By.XPATH, "//button[contains(., '创建新闻')]")
    TABLE_ROWS = (By.CSS_SELECTOR, ".el-table__body-wrapper tbody tr")
    PAGINATION = (By.CSS_SELECTOR, ".el-pagination")
    STATUS_FILTER = (By.CSS_SELECTOR, "input[placeholder='全部']")

    # ── Create/Edit Locators ──────────────────────────────────────

    TITLE_INPUT = (By.CSS_SELECTOR, "input[placeholder*='标题']")
    RICH_EDITOR = (By.CSS_SELECTOR, ".ql-editor")
    SUMMARY_INPUT = (By.CSS_SELECTOR, "input[placeholder*='摘要'], textarea[placeholder*='摘要']")
    CATEGORY_SELECT = (By.CSS_SELECTOR, "input[placeholder*='分类']")
    COVER_UPLOAD = (By.CSS_SELECTOR, "input[type='file']")
    SUBMIT_BUTTON = (By.XPATH, "//button[contains(., '保存') or contains(., '提交')]")

    # ── Navigation ────────────────────────────────────────────────

    def navigate_to_list(self):
        super().navigate("/news")
        self.wait_for_page_load()
        return self

    def navigate_to_create(self):
        super().navigate("/news/create")
        self.wait_for_page_load()
        return self

    # ── List Actions ──────────────────────────────────────────────

    def search(self, keyword: str):
        search_el = self.find_visible(*self.SEARCH_INPUT)
        self.send_keys(search_el, keyword)
        search_btn = self.find_clickable(*self.SEARCH_BUTTON)
        self.click(search_btn)
        self.wait_for_page_load()
        return self

    def click_create(self):
        btn = self.find_clickable(*self.CREATE_BUTTON)
        self.click(btn)
        self.wait_for_page_load()
        return self

    def click_edit(self, row_index: int = 0):
        row = self.el_table_row(row_index)
        edit_btn = row.find_element(By.XPATH, ".//button[contains(., '编辑')]")
        self.click(edit_btn)
        self.wait_for_page_load()
        return self

    def click_delete(self, row_index: int = 0):
        row = self.el_table_row(row_index)
        del_btn = row.find_element(By.XPATH, ".//button[contains(., '删除')]")
        self.click(del_btn)
        return self

    def click_view(self, row_index: int = 0):
        row = self.el_table_row(row_index)
        view_btn = row.find_element(By.XPATH, ".//button[contains(., '查看')]")
        self.click(view_btn)
        self.wait_for_page_load()
        return self

    def click_approve(self, row_index: int = 0):
        row = self.el_table_row(row_index)
        approve_btn = row.find_element(By.XPATH, ".//button[contains(., '通过')]")
        self.click(approve_btn)
        return self

    def reset_search(self):
        btn = self.find_clickable(*self.RESET_BUTTON)
        self.click(btn)
        self.wait_for_page_load()
        return self

    # ── Create/Edit Actions ───────────────────────────────────────

    def fill_title(self, title: str):
        el = self.find_visible(*self.TITLE_INPUT)
        self.send_keys(el, title)
        return self

    def fill_content(self, content: str):
        el = self.find_visible(*self.RICH_EDITOR)
        self.send_keys(el, content)
        return self

    def submit_form(self):
        btn = self.find_clickable(*self.SUBMIT_BUTTON)
        self.click(btn)
        return self

    # ── Assertions ────────────────────────────────────────────────

    def assert_news_list_loaded(self):
        self.assert_url_contains("news")
        self.wait_for_page_load()

    def get_row_count(self) -> int:
        return len(self.find_elements(*self.TABLE_ROWS))

    def assert_create_button_visible(self):
        self.find_visible(*self.CREATE_BUTTON)

    def assert_create_button_not_visible(self):
        assert not self.is_visible(*self.CREATE_BUTTON), \
            "Create button should NOT be visible"

    def assert_on_create_page(self):
        self.assert_url_contains("news/create")
