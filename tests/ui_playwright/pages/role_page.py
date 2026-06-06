"""Role Management Page Object for Playwright tests."""
from playwright.sync_api import Page
from .base_page import BasePage


class RolePage(BasePage):
    """Page object for the role/permission management page /role."""

    def __init__(self, page: Page, base_url: str = "http://localhost:5173"):
        super().__init__(page, base_url)

    # ── Locators ──────────────────────────────────────────────────

    @property
    def create_button(self):
        return self.page.locator("button:has-text('新增角色'), button:has-text('新建'), button:has-text('创建'), button:has-text('New')")

    @property
    def table_rows(self):
        return self.page.locator(".el-table__body-wrapper tbody tr")

    @property
    def role_name_input(self):
        return self.page.locator("input[placeholder*='角色名'], input[placeholder*='名称']")

    @property
    def role_code_input(self):
        return self.page.locator(".el-dialog:visible input[placeholder*='如 editor'], input[placeholder*='编码'], input[placeholder*='Code']")

    @property
    def description_input(self):
        return self.page.locator("input[placeholder*='描述'], textarea[placeholder*='描述']")

    @property
    def permission_tree(self):
        return self.page.locator(".el-tree")

    @property
    def submit_button(self):
        return self.page.locator(".el-dialog:visible button:has-text('确定'), .el-dialog:visible button:has-text('保存')")

    # ── Navigation ────────────────────────────────────────────────

    def navigate(self):
        super().navigate("/role")
        self.wait_for_load_state("networkidle")
        return self

    # ── Actions ───────────────────────────────────────────────────

    def click_create(self):
        self.create_button.click()
        return self

    def fill_role_name(self, name: str):
        self.role_name_input.fill(name)
        return self

    def fill_role_code(self, code: str):
        self.role_code_input.fill(code)
        return self

    def fill_description(self, desc: str):
        self.description_input.fill(desc)
        return self

    def toggle_permission(self, perm_label: str):
        """Toggle a permission checkbox in the tree."""
        self.permission_tree.locator(f"text={perm_label}").locator("..").locator(".el-checkbox").click()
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

    def assert_role_list_loaded(self):
        self.assert_url_contains("role")
        self.wait_for_load_state("networkidle")

    def assert_row_count(self, expected: int):
        self.assert_element_count(".el-table__body-wrapper tbody tr", expected)

    def assert_row_contains_text(self, row_index: int, text: str):
        row = self.el_table_row(row_index)
        assert text in row.text_content(), f"Row {row_index} should contain '{text}'"

    def get_row_count(self) -> int:
        return self.table_rows.count()
