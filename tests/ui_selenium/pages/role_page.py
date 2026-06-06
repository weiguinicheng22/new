"""Role Management Page Object for Selenium tests."""
from selenium.webdriver.common.by import By
from .base_page import BasePage


class RolePage(BasePage):
    """Page object for the role/permission management page /role."""

    CREATE_BUTTON = (By.XPATH, "//button[contains(., '新增角色')]")
    TABLE_ROWS = (By.CSS_SELECTOR, ".el-table__body-wrapper tbody tr")
    ROLE_NAME_INPUT = (By.CSS_SELECTOR, "input[placeholder*='角色名称']")
    ROLE_CODE_INPUT = (By.CSS_SELECTOR, "input[placeholder*='如 editor'], input[placeholder*='编码']")
    DESC_INPUT = (By.CSS_SELECTOR, "input[placeholder*='描述'], textarea[placeholder*='描述']")
    DIALOG_SAVE = (By.XPATH, "//div[contains(@class, 'el-dialog')]//button[contains(., '保存')]")
    DIALOG_CANCEL = (By.XPATH, "//div[contains(@class, 'el-dialog')]//button[contains(., '取消')]")

    def navigate(self):
        super().navigate("/role")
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

    def fill_role_name(self, name: str):
        el = self.find_visible(*self.ROLE_NAME_INPUT)
        self.send_keys(el, name)
        return self

    def fill_role_code(self, code: str):
        el = self.find_visible(*self.ROLE_CODE_INPUT)
        self.send_keys(el, code)
        return self

    def fill_description(self, desc: str):
        el = self.find_visible(*self.DESC_INPUT)
        self.send_keys(el, desc)
        return self

    def submit_dialog(self):
        btn = self.find_clickable(*self.DIALOG_SAVE)
        self.click(btn)
        return self

    def assert_list_loaded(self):
        self.assert_url_contains("role")
        self.wait_for_page_load()

    def get_row_count(self) -> int:
        return len(self.find_elements(*self.TABLE_ROWS))
