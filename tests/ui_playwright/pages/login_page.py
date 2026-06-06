"""Login Page Object for Playwright tests."""
from playwright.sync_api import Page
from .base_page import BasePage


class LoginPage(BasePage):
    """Page object for the login page /login."""

    def __init__(self, page: Page, base_url: str = "http://localhost:5173"):
        super().__init__(page, base_url)

    # ── Locators ──────────────────────────────────────────────────

    @property
    def username_input(self):
        return self.page.locator("input[placeholder*='用户名'], input[placeholder*='User']")

    @property
    def password_input(self):
        return self.page.locator("input[placeholder*='密码'], input[type='password']")

    @property
    def login_button(self):
        return self.page.locator(".login-btn, button:has-text('登 录'), button:has-text('Login')")

    @property
    def error_message(self):
        return self.page.locator(".el-message--error, .el-alert--error, .login-error")

    @property
    def captcha_input(self):
        return self.page.locator("input[placeholder*='验证码']")

    @property
    def captcha_image(self):
        return self.page.locator("img[alt*='验证码'], .captcha img")

    # ── Navigation ────────────────────────────────────────────────

    def navigate(self, path: str = "/login"):
        """Navigate to the login page or a given path."""
        super().navigate(path)
        self.wait_for_load_state("networkidle")
        return self

    # ── Actions ───────────────────────────────────────────────────

    def login(self, username: str, password: str):
        """Perform complete login flow."""
        self.username_input.fill(username)
        self.password_input.fill(password)
        # Fill captcha if present
        captcha_display = self.page.locator(".captcha-code")
        if captcha_display.is_visible():
            captcha_text = captcha_display.text_content()
            captcha_input = self.page.locator("input[placeholder*='验证码']")
            if captcha_input.is_visible() and captcha_text:
                captcha_input.fill(captcha_text)
        self.login_button.click()
        return self

    def fill_username(self, username: str):
        self.username_input.fill(username)
        return self

    def fill_password(self, password: str):
        self.password_input.fill(password)
        return self

    def submit(self):
        self.login_button.click()
        return self

    def clear_form(self):
        self.username_input.clear()
        self.password_input.clear()
        return self

    # ── Assertions ────────────────────────────────────────────────

    def assert_login_error(self, expected_text: str = None):
        """Assert an error message is displayed on login."""
        if expected_text:
            self.assert_text_visible(expected_text)
        else:
            self.assert_element_visible(".el-message--error, .login-error, .el-alert--error")

    def assert_login_button_disabled(self):
        """Assert the login button is disabled."""
        assert self.login_button.is_disabled(), "Login button should be disabled"

    def assert_login_button_enabled(self):
        """Assert the login button is enabled."""
        assert self.login_button.is_enabled(), "Login button should be enabled"

    def assert_redirected_to_dashboard(self):
        """Assert successful login redirects to dashboard."""
        self.wait_for_url("**/dashboard**", timeout=10000)

    def assert_still_on_login(self):
        """Assert we are still on the login page."""
        assert "/login" in self.page.url, f"Expected to be on /login but was on {self.page.url}"

    def assert_validation_message(self, text: str):
        """Assert a form validation message is shown."""
        self.assert_text_visible(text)

    # ── State ─────────────────────────────────────────────────────

    def is_login_button_disabled(self) -> bool:
        return self.login_button.is_disabled()

    def get_username_value(self) -> str:
        return self.username_input.input_value()

    def get_password_value(self) -> str:
        return self.password_input.input_value()
