"""Selenium fixtures for UI automation tests."""
import pytest
import sys
import os
import glob
import shutil
import allure
from selenium import webdriver

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.firefox.service import Service as FirefoxService
from selenium.webdriver.edge.service import Service as EdgeService
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from selenium.webdriver.edge.options import Options as EdgeOptions

# ---------------------------------------------------------------------------
# Local browser & driver binary detection (Windows)
# ---------------------------------------------------------------------------
_CHROME_CANDIDATES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
]
_EDGE_CANDIDATES = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
]
_DRIVER_SEARCH_ROOTS = [
    os.path.join(os.path.expanduser("~"), ".wdm"),
    r"C:\Program Files\Google\Chrome\Application",
]


def _find_binary(candidates):
    for p in candidates:
        if os.path.isfile(p):
            return p
    return None


def _find_chromedriver():
    for root in _DRIVER_SEARCH_ROOTS:
        if os.path.isdir(root):
            matches = glob.glob(os.path.join(root, "**", "chromedriver.exe"), recursive=True)
            if matches:
                matches.sort(key=lambda p: os.path.getmtime(p), reverse=True)
                return matches[0]
    chrome = _find_binary(_CHROME_CANDIDATES)
    if chrome:
        candidate = os.path.join(os.path.dirname(chrome), "chromedriver.exe")
        if os.path.isfile(candidate):
            return candidate
    found = shutil.which("chromedriver")
    if found:
        return found
    return None


def _detect_local_browser():
    if _find_binary(_CHROME_CANDIDATES):
        return "chrome"
    if _find_binary(_EDGE_CANDIDATES):
        return "edge"
    return "chrome"


def pytest_addoption(parser):
    parser.addoption(
        "--browser", default="auto",
        choices=["auto", "chrome", "firefox", "edge"],
        help="Browser to run Selenium tests against (auto = detect locally installed)",
    )
    parser.addoption("--headless", action="store_true", default=False,
                     help="Run browser in headless mode")
    parser.addoption("--baseurl", default=None,
                     help="Override base URL for frontend")
    parser.addoption("--selenium-grid-url", default=None,
                     help="Remote Selenium Grid URL")


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if report.when == "call" and report.failed:
        drv = item.funcargs.get("driver")
        if drv:
            try:
                screenshot = drv.get_screenshot_as_png()
                allure.attach(screenshot, name="failure_screenshot",
                              attachment_type=allure.attachment_type.PNG)
            except Exception:
                pass


@pytest.fixture
def browser_name(request):
    name = request.config.getoption("--browser", default="auto")
    if name == "auto":
        return _detect_local_browser()
    return name


@pytest.fixture
def headless(request):
    return request.config.getoption("--headless", default=False)


@pytest.fixture
def base_url(request):
    return request.config.getoption("--baseurl") or os.environ.get("FRONTEND_URL", "http://localhost:5173")


@pytest.fixture
def grid_url(request):
    return request.config.getoption("--selenium-grid-url")


@pytest.fixture
def driver(browser_name, headless, grid_url):
    if grid_url:
        options = _make_remote_options(browser_name, headless)
        drv = webdriver.Remote(command_executor=grid_url, options=options)
    elif browser_name == "firefox":
        options = FirefoxOptions()
        if headless:
            options.add_argument("--headless")
        drv = webdriver.Firefox(options=options)
    elif browser_name == "edge":
        options = EdgeOptions()
        if headless:
            options.add_argument("--headless=new")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        binary = _find_binary(_EDGE_CANDIDATES)
        if binary:
            options.binary_location = binary
        drv = webdriver.Edge(options=options)
    else:
        options = ChromeOptions()
        if headless:
            options.add_argument("--headless=new")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--window-size=1920,1080")
        binary = _find_binary(_CHROME_CANDIDATES)
        if binary:
            options.binary_location = binary
        chromedriver_path = _find_chromedriver()
        if chromedriver_path:
            service = ChromeService(executable_path=chromedriver_path)
        else:
            service = ChromeService()
        drv = webdriver.Chrome(service=service, options=options)

    drv.implicitly_wait(10)
    drv.set_window_size(1920, 1080)
    yield drv
    drv.quit()


def _make_remote_options(browser_name, headless):
    if browser_name == "firefox":
        options = FirefoxOptions()
    elif browser_name == "edge":
        options = EdgeOptions()
    else:
        options = ChromeOptions()
    if headless:
        options.add_argument("--headless=new")
    return options
