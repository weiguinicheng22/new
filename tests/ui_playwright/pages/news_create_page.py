"""News Create/Edit Page Object for Playwright tests."""
from playwright.sync_api import Page, expect
from .base_page import BasePage


class NewsCreatePage(BasePage):
    """Page object for news creation/editing /news/create and /news/:id/edit."""

    def __init__(self, page: Page, base_url: str = "http://localhost:5173"):
        super().__init__(page, base_url)

    # ── Locators ──────────────────────────────────────────────────

    @property
    def title_input(self):
        return self.page.locator("input[placeholder*='标题'], input[placeholder*='Title']")

    @property
    def summary_input(self):
        return self.page.locator("input[placeholder*='摘要'], textarea[placeholder*='摘要'], input[placeholder*='Summary']")

    @property
    def cover_upload_input(self):
        return self.page.locator("input[type='file']").first

    @property
    def category_select(self):
        return self.page.locator("input[placeholder*='分类'], .el-select:has-text('分类')")

    @property
    def status_select(self):
        return self.page.locator("input[placeholder*='状态'], .el-select:has-text('状态')")

    @property
    def rich_editor(self):
        return self.page.locator(".ql-editor, .editor, [contenteditable='true']")

    @property
    def submit_button(self):
        return self.page.locator("button:has-text('提交'), button:has-text('保存'), button:has-text('Submit'), button:has-text('Save')")

    @property
    def cancel_button(self):
        return self.page.locator("button:has-text('取消'), button:has-text('Cancel')")

    # ── Navigation ────────────────────────────────────────────────

    def navigate_to_create(self):
        super().navigate("/news/create")
        self.wait_for_load_state("networkidle")
        return self

    def navigate_to_edit(self, news_id: int):
        super().navigate(f"/news/{news_id}/edit")
        self.wait_for_load_state("networkidle")
        return self

    # ── Actions ───────────────────────────────────────────────────

    def fill_title(self, title: str):
        """Fill the news title field."""
        self.title_input.fill(title)
        return self

    def fill_summary(self, summary: str):
        """Fill the news summary field."""
        self.summary_input.fill(summary)
        return self

    def fill_rich_text(self, content: str):
        """Type content into the rich text editor."""
        self.rich_editor.fill(content)
        return self

    def clear_rich_text(self):
        """Clear the rich text editor."""
        self.rich_editor.clear()
        return self

    def set_rich_text_html(self, html_content: str):
        """Set rich editor content via JavaScript (for XSS tests)."""
        self.page.evaluate(f"""
            const editor = document.querySelector('.ql-editor');
            if (editor) editor.innerHTML = `{html_content}`;
        """)
        return self

    def upload_cover(self, file_path: str):
        """Upload a cover image."""
        self.cover_upload_input.set_input_files(file_path)
        return self

    def select_category(self, category_name: str):
        """Select a category from the dropdown."""
        self.category_select.click()
        self.page.locator(".el-select-dropdown__item", has_text=category_name).click()
        return self

    def select_status(self, status_text: str):
        """Select a status from the dropdown."""
        self.status_select.click()
        self.page.locator(".el-select-dropdown__item", has_text=status_text).click()
        return self

    def submit(self):
        """Click the submit button."""
        self.submit_button.click()
        return self

    def cancel(self):
        """Click the cancel button."""
        self.cancel_button.click()
        return self

    # ── Assertions ────────────────────────────────────────────────

    def assert_on_create_page(self):
        self.assert_url_contains("news/create")

    def assert_on_edit_page(self):
        self.assert_url_contains("edit")

    def assert_title_value(self, expected: str):
        self.assert_value(self.title_input, expected)

    def assert_validation_error(self, text: str = None):
        """Assert a form validation error is shown."""
        if text:
            self.assert_text_visible(text)
        else:
            expect(self.page.locator(".el-form-item__error, .el-message--error").first).to_be_visible()

    def assert_submit_success(self):
        """Assert the form was submitted successfully."""
        self.assert_toast()

    def get_title_value(self) -> str:
        return self.title_input.input_value()

    def get_rich_text_content(self) -> str:
        return self.rich_editor.text_content()
