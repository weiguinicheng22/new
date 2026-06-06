"""Login Page Object for Selenium tests."""
from selenium.webdriver.common.by import By
from .base_page import BasePage


class LoginPage(BasePage):
    """Page object for the login page."""

    # ── Locators ──────────────────────────────────────────────────

    USERNAME_INPUT = (By.CSS_SELECTOR, "input[placeholder*='用户名']")
    PASSWORD_INPUT = (By.CSS_SELECTOR, "input[placeholder*='密码'], input[type='password']")
    LOGIN_BUTTON = (By.XPATH, "//button[contains(@class, 'login-btn')]")
    ERROR_MSG = (By.CSS_SELECTOR, ".el-message--error, .el-alert--error")
    LOADING_SPINNER = (By.CSS_SELECTOR, ".el-loading-mask")

    # ── Navigation ────────────────────────────────────────────────

    def navigate(self, path="/login"):
        super().navigate(path)
        self.wait_for_page_load()
        return self

    # ── Actions ───────────────────────────────────────────────────

    def login(self, username: str, password: str):
        username_el = self.find_visible(*self.USERNAME_INPUT)
        password_el = self.find_visible(*self.PASSWORD_INPUT)
        self.send_keys(username_el, username)
        self.send_keys(password_el, password)
        # Fill captcha if present
        try:
            captcha_el = self.driver.find_element(By.CSS_SELECTOR, ".captcha-code")
            captcha_text = captcha_el.text
            if captcha_text:
                captcha_input = self.driver.find_element(By.CSS_SELECTOR, "input[placeholder*='验证码']")
                captcha_input.clear()
                captcha_input.send_keys(captcha_text)
        except Exception:
            pass
        login_btn = self.find_clickable(*self.LOGIN_BUTTON)
        self.click(login_btn)
        return self

    def fill_username(self, username: str):
        el = self.find_visible(*self.USERNAME_INPUT)
        self.send_keys(el, username)
        return self

    def fill_password(self, password: str):
        el = self.find_visible(*self.PASSWORD_INPUT)
        self.send_keys(el, password)
        return self

    def submit(self):
        btn = self.find_clickable(*self.LOGIN_BUTTON)
        self.click(btn)
        return self

    # ── Assertions ────────────────────────────────────────────────

    def assert_redirected_to_dashboard(self):
        self.wait_for_url_not_contains("/login", timeout=10)
        self.wait_for_page_load()

    def assert_still_on_login(self):
        self.wait_for_page_load()
        assert "/login" in self.driver.current_url, \
            f"Expected /login but got {self.driver.current_url}"

    def assert_error_displayed(self):
        self.find_visible(*self.ERROR_MSG, timeout=5)

    def assert_validation_message(self, text: str):
        self.wait_for_text(text, timeout=5)

    def is_login_button_enabled(self) -> bool:
        btn = self.find(*self.LOGIN_BUTTON)
        return btn.is_enabled()
