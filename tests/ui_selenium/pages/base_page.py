"""Base Page Object Model for Selenium UI tests."""
import os
import allure
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from typing import Optional, List


class BasePage:
    """Base page class providing common Selenium operations."""

    def __init__(self, driver: WebDriver, base_url: str = "http://localhost:5173"):
        self.driver = driver
        self.base_url = base_url
        self.wait = WebDriverWait(driver, 10)

    # ── Navigation ────────────────────────────────────────────────

    def navigate(self, path: str = "/"):
        url = f"{self.base_url}{path}"
        with allure.step(f"Navigate to {url}"):
            self.driver.get(url)

    def get_current_url(self) -> str:
        return self.driver.current_url

    def get_page_title(self) -> str:
        return self.driver.title

    def reload(self):
        self.driver.refresh()

    def go_back(self):
        self.driver.back()

    def go_forward(self):
        self.driver.forward()

    # ── Finding Elements ──────────────────────────────────────────

    def find(self, by: By, value: str, timeout: int = 10) -> WebElement:
        return WebDriverWait(self.driver, timeout).until(
            EC.presence_of_element_located((by, value))
        )

    def find_visible(self, by: By, value: str, timeout: int = 10) -> WebElement:
        return WebDriverWait(self.driver, timeout).until(
            EC.visibility_of_element_located((by, value))
        )

    def find_clickable(self, by: By, value: str, timeout: int = 10) -> WebElement:
        return WebDriverWait(self.driver, timeout).until(
            EC.element_to_be_clickable((by, value))
        )

    def find_elements(self, by: By, value: str) -> List[WebElement]:
        return self.driver.find_elements(by, value)

    def find_by_xpath(self, xpath: str) -> WebElement:
        return self.find(By.XPATH, xpath)

    def find_by_css(self, css: str) -> WebElement:
        return self.find(By.CSS_SELECTOR, css)

    def find_by_text(self, text: str, tag: str = "*") -> WebElement:
        return self.find_by_xpath(f"//{tag}[contains(., '{text}')]")

    def is_present(self, by: By, value: str, timeout: int = 3) -> bool:
        try:
            WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located((by, value))
            )
            return True
        except TimeoutException:
            return False

    def is_visible(self, by: By, value: str, timeout: int = 3) -> bool:
        try:
            WebDriverWait(self.driver, timeout).until(
                EC.visibility_of_element_located((by, value))
            )
            return True
        except TimeoutException:
            return False

    # ── Element Helpers ────────────────────────────────────────────

    def get_text(self, element: WebElement) -> str:
        return element.text

    def get_attribute(self, element: WebElement, name: str) -> str:
        return element.get_attribute(name)

    # ── Waiting ───────────────────────────────────────────────────

    def wait_for_element(self, by: By, value: str, timeout: int = 10):
        self.find_visible(by, value, timeout)

    def wait_for_url_contains(self, text: str, timeout: int = 10):
        WebDriverWait(self.driver, timeout).until(
            EC.url_contains(text)
        )

    def wait_for_url_not_contains(self, text: str, timeout: int = 10):
        WebDriverWait(self.driver, timeout).until(
            lambda d: text not in d.current_url
        )

    def wait_for_text(self, text: str, timeout: int = 10):
        """Wait for text to appear anywhere on the page."""
        WebDriverWait(self.driver, timeout).until(
            EC.presence_of_element_located((By.XPATH, f"//*[contains(., '{text}')]"))
        )

    def wait_for_page_load(self):
        """Wait for page to load (via document.readyState)."""
        WebDriverWait(self.driver, 10).until(
            lambda d: d.execute_script("return document.readyState") == "complete"
        )

    # ── Actions ───────────────────────────────────────────────────

    def click(self, element: WebElement):
        with allure.step(f"Click element"):
            element.click()

    def js_click(self, element: WebElement):
        """Click via JavaScript (useful for hidden/overlaid elements)."""
        self.driver.execute_script("arguments[0].click();", element)

    def send_keys(self, element: WebElement, text: str):
        with allure.step(f"Type '{text}'"):
            element.clear()
            element.send_keys(text)

    def clear_input(self, element: WebElement):
        element.clear()

    def select_dropdown_by_text(self, element: WebElement, text: str):
        """Select from an Element Plus-like dropdown."""
        element.click()
        option = self.find_visible(By.XPATH, f"//*[contains(@class, 'el-select-dropdown__item') and contains(., '{text}')]")
        option.click()

    def hover(self, element: WebElement):
        ActionChains(self.driver).move_to_element(element).perform()

    def scroll_to(self, element: WebElement):
        self.driver.execute_script("arguments[0].scrollIntoView(true);", element)

    def right_click(self, element: WebElement):
        ActionChains(self.driver).context_click(element).perform()

    def double_click(self, element: WebElement):
        ActionChains(self.driver).double_click(element).perform()

    def drag_and_drop(self, source: WebElement, target: WebElement):
        ActionChains(self.driver).drag_and_drop(source, target).perform()

    def upload_file(self, element: WebElement, file_path: str):
        element.send_keys(os.path.abspath(file_path))

    # ── Element Plus component helpers ────────────────────────────

    def el_input_by_placeholder(self, placeholder: str) -> WebElement:
        return self.find_by_css(f"input[placeholder='{placeholder}']")

    def el_button_by_text(self, text: str) -> WebElement:
        return self.find_by_xpath(
            f"//button[contains(@class, 'el-button') and contains(., '{text}')]"
        )

    def el_table_row(self, index: int = 0) -> WebElement:
        rows = self.find_elements(By.CSS_SELECTOR, ".el-table__body-wrapper tbody tr")
        return rows[index] if len(rows) > index else None

    def el_dialog(self) -> Optional[WebElement]:
        try:
            return self.find_visible(By.CSS_SELECTOR, ".el-dialog", timeout=3)
        except (TimeoutException, NoSuchElementException):
            return None

    def el_message_box(self) -> Optional[WebElement]:
        try:
            return self.find_visible(By.CSS_SELECTOR, ".el-message-box", timeout=3)
        except (TimeoutException, NoSuchElementException):
            return None

    def el_toast(self) -> Optional[WebElement]:
        try:
            return self.find_visible(By.CSS_SELECTOR, ".el-message, .el-notification", timeout=3)
        except (TimeoutException, NoSuchElementException):
            return None

    # ── Assertions ────────────────────────────────────────────────

    def assert_url_contains(self, text: str):
        assert text in self.driver.current_url, \
            f"URL should contain '{text}', but is '{self.driver.current_url}'"

    def assert_element_visible(self, by: By, value: str, timeout: int = 5):
        self.find_visible(by, value, timeout)

    def assert_text_visible(self, text: str, timeout: int = 5):
        self.wait_for_text(text, timeout)

    def assert_page_title(self, title: str):
        assert title in self.driver.title, \
            f"Page title should contain '{title}', but is '{self.driver.title}'"

    def assert_toast_contains(self, text: str):
        toast = self.el_toast()
        if toast:
            assert text in toast.text, f"Toast should contain '{text}', got '{toast.text}'"

    # ── Screenshot ────────────────────────────────────────────────

    def take_screenshot(self, name: str = "screenshot") -> str:
        path = f"reports/screenshots/{name}.png"
        os.makedirs(os.path.dirname(path), exist_ok=True)
        self.driver.save_screenshot(path)
        allure.attach.file(path, name=name, attachment_type=allure.attachment_type.PNG)
        return path

    # ── JavaScript Execution ──────────────────────────────────────

    def execute_script(self, script: str, *args):
        return self.driver.execute_script(script, *args)

    def get_local_storage(self, key: str) -> Optional[str]:
        return self.execute_script(f"return localStorage.getItem('{key}')")

    def set_local_storage(self, key: str, value: str):
        self.execute_script(f"localStorage.setItem('{key}', '{value}')")

    def clear_local_storage(self):
        self.execute_script("localStorage.clear()")

    # ── Window / Frame / Alert ────────────────────────────────────

    def switch_to_new_window(self):
        """Switch to the most recently opened window/tab."""
        self.driver.switch_to.window(self.driver.window_handles[-1])

    def switch_to_frame(self, element: WebElement):
        self.driver.switch_to.frame(element)

    def switch_to_default_content(self):
        self.driver.switch_to.default_content()

    def accept_alert(self):
        self.driver.switch_to.alert.accept()

    def dismiss_alert(self):
        self.driver.switch_to.alert.dismiss()

    def get_alert_text(self) -> str:
        return self.driver.switch_to.alert.text
