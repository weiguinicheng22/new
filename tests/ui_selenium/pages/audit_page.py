"""Audit Log Page Object for Selenium tests."""
from selenium.webdriver.common.by import By
from .base_page import BasePage


class AuditPage(BasePage):
    """Page object for the audit log page /audit."""

    TABLE_ROWS = (By.CSS_SELECTOR, ".el-table__body-wrapper tbody tr")
    TABLE = (By.CSS_SELECTOR, ".el-table")
    MODULE_FILTER = (By.XPATH, "//div[contains(@class, 'el-form-item') and contains(., '操作模块')]//div[contains(@class, 'el-select')]")
    USERNAME_INPUT = (By.CSS_SELECTOR, "input[placeholder*='用户名']")
    SEARCH_BUTTON = (By.XPATH, "//button[contains(., '查询')]")
    PAGINATION = (By.CSS_SELECTOR, ".el-pagination")
    DETAIL_BUTTONS = (By.XPATH, "//button[contains(., '查看')]")

    def navigate(self):
        super().navigate("/audit")
        self.wait_for_page_load()
        return self

    def filter_by_module(self, module_label: str):
        import time
        trigger = self.find_clickable(*self.MODULE_FILTER)
        self.js_click(trigger)
        time.sleep(0.5)
        option = self.find_visible(By.XPATH,
            f"//li[contains(@class, 'el-select-dropdown__item')]//span[contains(., '{module_label}')]", timeout=5)
        self.click(option)
        btn = self.find_clickable(*self.SEARCH_BUTTON)
        self.click(btn)
        self.wait_for_page_load()
        return self

    def filter_by_username(self, username: str):
        el = self.find_visible(*self.USERNAME_INPUT)
        self.send_keys(el, username)
        btn = self.find_clickable(*self.SEARCH_BUTTON)
        self.click(btn)
        self.wait_for_page_load()
        return self

    def view_detail(self, row_index: int = 0):
        row = self.el_table_row(row_index)
        detail_btn = row.find_element(By.XPATH, ".//button[contains(., '查看')]")
        self.click(detail_btn)
        self.wait_for_page_load()
        return self

    def assert_list_loaded(self):
        self.assert_url_contains("audit")
        self.wait_for_page_load()

    def get_row_count(self) -> int:
        return len(self.find_elements(*self.TABLE_ROWS))
