"""Base Page Object Model for Playwright UI tests."""
import re
from playwright.sync_api import Page, Locator, expect
from typing import Optional, List, Dict
import allure
import os


class BasePage:
    """Base page class providing common Playwright operations."""

    def __init__(self, page: Page, base_url: str = "http://localhost:5173"):
        self.page = page
        self.base_url = base_url

    # ── Navigation ────────────────────────────────────────────────

    def navigate(self, path: str = "/"):
        """Navigate to a path relative to base URL."""
        url = f"{self.base_url}{path}"
        with allure.step(f"Navigate to {url}"):
            self.page.goto(url)

    def get_current_url(self) -> str:
        return self.page.url

    def assert_url_contains(self, text: str):
        """Assert the current URL contains the given text."""
        expect(self.page).to_have_url(re.compile(f".*{re.escape(text)}.*"))

    def get_page_title(self) -> str:
        return self.page.title()

    def reload(self):
        self.page.reload()

    def go_back(self):
        self.page.go_back()

    # ── Locators ──────────────────────────────────────────────────

    def locator(self, selector: str) -> Locator:
        return self.page.locator(selector)

    def get_by_text(self, text: str, exact: bool = False) -> Locator:
        return self.page.get_by_text(text, exact=exact)

    def get_by_role(self, role: str, **kwargs) -> Locator:
        return self.page.get_by_role(role, **kwargs)

    def get_by_placeholder(self, placeholder: str) -> Locator:
        return self.page.get_by_placeholder(placeholder)

    def get_by_label(self, label: str) -> Locator:
        return self.page.get_by_label(label)

    def get_by_test_id(self, test_id: str) -> Locator:
        return self.page.get_by_test_id(test_id)

    # ── Waiting ───────────────────────────────────────────────────

    def wait_for_element(self, selector: str, timeout: int = 10000):
        """Wait for an element to be visible."""
        self.page.wait_for_selector(selector, state="visible", timeout=timeout)

    def wait_for_url(self, url_pattern: str, timeout: int = 10000):
        """Wait for URL to match pattern."""
        self.page.wait_for_url(url_pattern, timeout=timeout)

    def wait_for_response(self, url_pattern: str, timeout: int = 10000):
        """Wait for a network response matching pattern."""
        with self.page.expect_response(url_pattern, timeout=timeout) as resp:
            return resp

    def wait_for_load_state(self, state: str = "networkidle"):
        """Wait for page load state."""
        self.page.wait_for_load_state(state)

    # ── Actions ───────────────────────────────────────────────────

    def click(self, selector: str):
        with allure.step(f"Click {selector}"):
            self.page.locator(selector).click()

    def double_click(self, selector: str):
        self.page.locator(selector).dblclick()

    def fill(self, selector: str, value: str):
        with allure.step(f"Fill {selector} = {value}"):
            loc = self.page.locator(selector)
            loc.fill("")
            loc.fill(value)

    def type(self, selector: str, text: str, delay: int = 50):
        """Type text character by character."""
        self.page.locator(selector).type(text, delay=delay)

    def clear_input(self, selector: str):
        self.page.locator(selector).clear()

    def select_option(self, selector: str, value: str):
        """Select an option from a <select> element by value."""
        self.page.locator(selector).select_option(value)

    def check(self, selector: str):
        self.page.locator(selector).check()

    def upload_file(self, selector: str, file_path: str):
        """Upload a file using a file input."""
        self.page.locator(selector).set_input_files(file_path)

    def hover(self, selector: str):
        self.page.locator(selector).hover()

    def scroll_to(self, selector: str):
        self.page.locator(selector).scroll_into_view_if_needed()

    # ── Form helpers ──────────────────────────────────────────────

    def fill_form(self, data: Dict[str, str]):
        """Fill multiple form fields at once. data keys are CSS selectors, values are text."""
        for selector, value in data.items():
            self.fill(selector, value)

    def select_dropdown(self, trigger_selector: str, option_text: str):
        """Select an option from an Element Plus select dropdown."""
        self.page.locator(trigger_selector).click()
        self.page.locator(f".el-select-dropdown:visible .el-select-dropdown__item",
                          has_text=option_text).click()

    # ── Element Plus component helpers ────────────────────────────

    def el_input(self, placeholder: str) -> Locator:
        """Get an Element Plus input by placeholder text."""
        return self.page.locator(f"input[placeholder='{placeholder}']")

    def el_button(self, text: str) -> Locator:
        """Get an Element Plus button by text content."""
        return self.page.locator(".el-button", has_text=text)

    def el_table_row(self, index: int = 0) -> Locator:
        """Get a row from an Element Plus table."""
        return self.page.locator(f".el-table__body-wrapper tbody tr:nth-child({index + 1})")

    def el_dialog(self) -> Locator:
        """Get the visible Element Plus dialog."""
        return self.page.locator(".el-dialog:visible")

    def el_message_box(self) -> Locator:
        """Get the visible Element Plus message box."""
        return self.page.locator(".el-message-box:visible")

    def el_message(self) -> Locator:
        """Get the visible Element Plus message/toast."""
        return self.page.locator(".el-message")

    def el_notification(self) -> Locator:
        """Get the visible Element Plus notification."""
        return self.page.locator(".el-notification")

    # ── Assertions ────────────────────────────────────────────────

    def assert_element_visible(self, selector: str, timeout: int = 5000):
        expect(self.page.locator(selector)).to_be_visible(timeout=timeout)

    def assert_element_hidden(self, selector: str):
        expect(self.page.locator(selector)).to_be_hidden()

    def assert_element_count(self, selector: str, count: int):
        expect(self.page.locator(selector)).to_have_count(count)

    def assert_text_visible(self, text: str):
        expect(self.page.get_by_text(text).first).to_be_visible()

    def assert_text_not_visible(self, text: str):
        expect(self.page.get_by_text(text)).to_be_hidden()

    def assert_has_text(self, selector: str, text: str):
        expect(self.page.locator(selector)).to_contain_text(text)

    def assert_value(self, selector: str, value: str):
        expect(self.page.locator(selector)).to_have_value(value)

    def assert_toast(self, expected_text: str = None):
        """Assert a toast/notification message appeared."""
        toast = self.page.locator(".el-message, .el-notification").first
        if expected_text:
            expect(toast).to_contain_text(expected_text)

    def assert_page_title(self, title: str):
        expect(self.page).to_have_title(title)

    # ── Screenshot ────────────────────────────────────────────────

    def take_screenshot(self, name: str = "screenshot") -> str:
        """Take a full-page screenshot and attach to Allure."""
        path = f"reports/screenshots/{name}.png"
        os.makedirs(os.path.dirname(path), exist_ok=True)
        self.page.screenshot(path=path, full_page=True)
        allure.attach.file(path, name=name, attachment_type=allure.attachment_type.PNG)
        return path

    # ── Keyboard ──────────────────────────────────────────────────

    def press_key(self, key: str):
        self.page.keyboard.press(key)

    # ── Cookie / Storage ──────────────────────────────────────────

    def get_local_storage(self, key: str) -> Optional[str]:
        return self.page.evaluate(f"localStorage.getItem('{key}')")

    def set_local_storage(self, key: str, value: str):
        self.page.evaluate(f"localStorage.setItem('{key}', '{value}')")

    def clear_local_storage(self):
        self.page.evaluate("localStorage.clear()")

    # ── Network ───────────────────────────────────────────────────

    def intercept_request(self, url_pattern: str, body: dict, status: int = 200):
        """Mock a network request response."""
        self.page.route(url_pattern, lambda route: route.fulfill(
            status=status, json=body
        ))

    def wait_for_api_call(self, url_pattern: str, timeout: int = 10000):
        """Wait for a specific API call to complete."""
        with self.page.expect_response(url_pattern, timeout=timeout) as resp_info:
            pass
        return resp_info.value
