"""User Management Page Object for Selenium tests."""
from selenium.webdriver.common.by import By
from .base_page import BasePage


class UserPage(BasePage):
    """Page object for user management."""

    CREATE_BUTTON = (By.XPATH, "//button[contains(., '新增用户')]")
    SEARCH_INPUT = (By.CSS_SELECTOR, "input[placeholder*='用户名'], input[placeholder*='关键字']")
    SEARCH_BUTTON = (By.XPATH, "//button[contains(., '查询')]")
    TABLE_ROWS = (By.CSS_SELECTOR, ".el-table__body-wrapper tbody tr")
    USERNAME_INPUT = (By.CSS_SELECTOR, ".el-dialog input[placeholder*='用户名']")
    NICKNAME_INPUT = (By.CSS_SELECTOR, "input[placeholder*='昵称']")
    EMAIL_INPUT = (By.CSS_SELECTOR, "input[placeholder*='邮箱']")
    PASSWORD_INPUT = (By.CSS_SELECTOR, "input[placeholder*='密码'], input[type='password']")
    DIALOG_SAVE = (By.XPATH, "//div[contains(@class, 'el-dialog')]//button[contains(., '保存') or contains(., '确定')]")
    DIALOG_CANCEL = (By.XPATH, "//div[contains(@class, 'el-dialog')]//button[contains(., '取消')]")

    def navigate(self):
        super().navigate("/user")
        self.wait_for_page_load()
        return self

    def click_create(self):
        btn = self.find_clickable(*self.CREATE_BUTTON)
        self.click(btn)
        return self

    def click_edit(self, row_index: int = 0):
        row = self.el_table_row(row_index)
        edit_btn = row.find_element(By.XPATH, ".//button[contains(., '编辑')]")
        self.click(edit_btn)
        return self

    def click_delete(self, row_index: int = 0):
        row = self.el_table_row(row_index)
        del_btn = row.find_element(By.XPATH, ".//button[contains(., '删除')]")
        self.click(del_btn)
        return self

    def fill_username(self, username: str):
        el = self.find_visible(*self.USERNAME_INPUT)
        self.send_keys(el, username)
        return self

    def fill_nickname(self, nickname: str):
        el = self.find_visible(*self.NICKNAME_INPUT)
        self.send_keys(el, nickname)
        return self

    def fill_email(self, email: str):
        el = self.find_visible(*self.EMAIL_INPUT)
        self.send_keys(el, email)
        return self

    def search(self, keyword: str):
        el = self.find_visible(*self.SEARCH_INPUT)
        self.send_keys(el, keyword)
        btn = self.find_clickable(*self.SEARCH_BUTTON)
        self.click(btn)
        self.wait_for_page_load()
        return self

    def submit_dialog(self):
        btn = self.find_clickable(*self.DIALOG_SAVE)
        self.click(btn)
        return self

    def assert_list_loaded(self):
        self.assert_url_contains("user")
        self.wait_for_page_load()

    def get_row_count(self) -> int:
        return len(self.find_elements(*self.TABLE_ROWS))
