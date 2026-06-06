"""Comment Management Page Object for Selenium tests."""
from selenium.webdriver.common.by import By
from .base_page import BasePage


class CommentPage(BasePage):
    """Page object for the comment management page /comment."""

    TABLE_ROWS = (By.CSS_SELECTOR, ".el-table__body-wrapper tbody tr")
    TABLE = (By.CSS_SELECTOR, ".el-table")
    STATUS_FILTER = (By.XPATH, "//div[contains(@class, 'el-form-item') and contains(., '状态')]//div[contains(@class, 'el-select')]")
    SEARCH_BUTTON = (By.XPATH, "//button[contains(., '查询')]")
    PAGINATION = (By.CSS_SELECTOR, ".el-pagination")

    def navigate(self):
        super().navigate("/comment")
        self.wait_for_page_load()
        return self

    def filter_by_status(self, status_text: str):
        import time
        trigger = self.find_clickable(*self.STATUS_FILTER)
        self.js_click(trigger)
        time.sleep(0.5)
        option = self.find_visible(By.XPATH,
            f"//li[contains(@class, 'el-select-dropdown__item')]//span[contains(., '{status_text}')]", timeout=5)
        self.click(option)
        btn = self.find_clickable(*self.SEARCH_BUTTON)
        self.click(btn)
        self.wait_for_page_load()
        return self

    def approve_comment(self, row_index: int = 0):
        row = self.el_table_row(row_index)
        approve_btn = row.find_element(By.XPATH, ".//button[contains(., '通过')]")
        self.click(approve_btn)
        self.wait_for_page_load()
        return self

    def click_delete(self, row_index: int = 0):
        row = self.el_table_row(row_index)
        del_btn = row.find_element(By.XPATH, ".//button[contains(., '删除')]")
        self.click(del_btn)
        return self

    def assert_list_loaded(self):
        self.assert_url_contains("comment")
        self.wait_for_page_load()

    def get_row_count(self) -> int:
        return len(self.find_elements(*self.TABLE_ROWS))
