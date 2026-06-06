"""User Management Page Object for Playwright tests."""
from playwright.sync_api import Page
from .base_page import BasePage


class UserPage(BasePage):
    """Page object for user management page /user."""

    def __init__(self, page: Page, base_url: str = "http://localhost:5173"):
        super().__init__(page, base_url)

    # ── Locators ──────────────────────────────────────────────────

    @property
    def create_button(self):
        return self.page.locator("button:has-text('新增用户'), button:has-text('新建'), button:has-text('创建'), button:has-text('New')")

    @property
    def search_input(self):
        return self.page.locator("input[placeholder*='用户名/昵称'], input[placeholder*='搜索'], input[placeholder*='关键字']")

    @property
    def table_rows(self):
        return self.page.locator(".el-table__body-wrapper tbody tr")

    @property
    def username_input(self):
        return self.page.locator(".el-dialog:visible input[placeholder*='用户名']")

    @property
    def password_input(self):
        return self.page.locator("input[type='password'], input[placeholder*='密码'], input[placeholder*='Password']")

    @property
    def nickname_input(self):
        return self.page.locator(".el-dialog:visible input[placeholder*='昵称']")

    @property
    def email_input(self):
        return self.page.locator("input[placeholder*='邮箱'], input[placeholder*='Email']")

    @property
    def phone_input(self):
        return self.page.locator("input[placeholder*='手机号'], input[placeholder*='电话'], input[placeholder*='Phone']")

    @property
    def role_select(self):
        return self.page.locator("input[placeholder*='请选择角色'], input[placeholder*='角色'], .el-select:has-text('角色')")

    @property
    def status_switch(self):
        return self.page.locator(".el-switch")

    @property
    def submit_button(self):
        return self.page.locator(".el-dialog:visible button:has-text('确定'), .el-dialog:visible button:has-text('保存')")

    # ── Navigation ────────────────────────────────────────────────

    def navigate(self):
        super().navigate("/user")
        self.wait_for_load_state("networkidle")
        return self

    # ── Actions ───────────────────────────────────────────────────

    def click_create(self):
        self.create_button.click()
        return self

    def fill_username(self, username: str):
        self.username_input.fill(username)
        return self

    def fill_password(self, password: str):
        if self.password_input.is_visible():
            self.password_input.fill(password)
        return self

    def fill_nickname(self, nickname: str):
        self.nickname_input.fill(nickname)
        return self

    def fill_email(self, email: str):
        self.email_input.fill(email)
        return self

    def fill_phone(self, phone: str):
        self.phone_input.fill(phone)
        return self

    def select_role(self, role_name: str):
        self.role_select.click()
        self.page.locator(".el-select-dropdown__item", has_text=role_name).click()
        return self

    def toggle_status(self, row_index: int = 0):
        # Status is toggled via the edit dialog — opens dialog, toggles, saves
        self.click_edit(row_index)
        self.wait_for_load_state("networkidle")
        switch = self.page.locator(".el-dialog:visible .el-switch")
        if switch.is_visible():
            switch.click()
            self.page.locator(".el-dialog:visible button:has-text('保存'), .el-dialog:visible button:has-text('确定')").click()
            self.wait_for_load_state("networkidle")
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

    def search(self, keyword: str):
        self.search_input.fill(keyword)
        self.page.locator("button:has-text('查询'), button:has-text('搜索')").click()
        self.wait_for_load_state("networkidle")
        return self

    # ── Assertions ────────────────────────────────────────────────

    def assert_user_list_loaded(self):
        self.assert_url_contains("user")
        self.wait_for_load_state("networkidle")

    def assert_row_count(self, expected: int):
        self.assert_element_count(".el-table__body-wrapper tbody tr", expected)

    def assert_row_contains_text(self, row_index: int, text: str):
        row = self.el_table_row(row_index)
        assert text in row.text_content(), f"Row {row_index} should contain '{text}'"

    def get_row_count(self) -> int:
        return self.table_rows.count()
