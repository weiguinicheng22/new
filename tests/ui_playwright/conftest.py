"""Playwright fixtures for UI automation tests."""
import pytest
import sys
import os
import allure
from playwright.sync_api import Browser, BrowserContext, Page, Playwright, sync_playwright

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def pytest_addoption(parser):
    parser.addoption("--browser", default="chromium", choices=["chromium", "firefox", "webkit"],
                     help="Browser to run tests against")
    parser.addoption("--headed", action="store_true", default=True,
                     help="Run browser in headed mode (default: visible)")
    parser.addoption("--headless", action="store_true", default=False,
                     help="Run browser in headless mode (no window)")
    parser.addoption("--slowmo", type=int, default=0,
                     help="Slow down Playwright operations by N milliseconds")
    parser.addoption("--video", default="off", choices=["on", "off", "retain-on-failure"],
                     help="Video recording mode")
    parser.addoption("--baseurl", default=None,
                     help="Override base URL for frontend")


@pytest.fixture(scope="session")
def playwright_instance():
    """Session-scoped Playwright instance."""
    pw = sync_playwright().start()
    yield pw
    pw.stop()


@pytest.fixture(scope="session")
def browser(playwright_instance: Playwright, request: pytest.FixtureRequest):
    """Session-scoped browser instance. Supports chromium, firefox, webkit."""
    browser_name = request.config.getoption("--browser", default="chromium")
    headless = request.config.getoption("--headless", default=False)
    headed = request.config.getoption("--headed", default=True) and not headless
    slowmo = request.config.getoption("--slowmo", default=0)

    launcher = getattr(playwright_instance, browser_name)
    browser = launcher.launch(headless=not headed, slow_mo=slowmo)
    yield browser
    browser.close()


@pytest.fixture
def context(browser: Browser, request: pytest.FixtureRequest):
    """Function-scoped browser context with video/screenshot/trace settings."""
    video = request.config.getoption("--video", default="off")
    context = browser.new_context(
        viewport={"width": 1280, "height": 800},
        record_video_dir="reports/videos" if video != "off" else None,
        locale="zh-CN",
    )
    yield context
    context.close()


@pytest.fixture
def page(context: BrowserContext, request: pytest.FixtureRequest):
    """Function-scoped page with auto-screenshot and trace on failure."""
    page = context.new_page()

    # Start tracing so failures can be replayed in Trace Viewer
    page.context.tracing.start(screenshots=True, snapshots=True)

    yield page

    if request.node.rep_call.failed if hasattr(request.node, "rep_call") else False:
        screenshot = page.screenshot(full_page=True)
        allure.attach(screenshot, name="failure_screenshot",
                      attachment_type=allure.attachment_type.PNG)
        # Preserve Playwright Trace for visual debugging on failure
        trace_path = f"reports/traces/{request.node.name}.zip"
        os.makedirs(os.path.dirname(trace_path), exist_ok=True)
        page.context.tracing.stop(path=trace_path)
        allure.attach.file(trace_path, name="playwright_trace",
                          attachment_type=allure.attachment_type.ZIP)
    else:
        page.context.tracing.stop()

    page.close()


@pytest.fixture
def mobile_context(browser: Browser, playwright_instance: Playwright):
    """Mobile-emulated browser context (iPhone 13)."""
    devices = playwright_instance.devices
    device = devices.get("iPhone 13", {})
    context = browser.new_context(**device) if device else browser.new_context(
        viewport={"width": 390, "height": 844},
        is_mobile=True,
        has_touch=True,
    )
    yield context
    context.close()


@pytest.fixture
def mobile_page(mobile_context: BrowserContext):
    """Page using mobile-emulated context."""
    page = mobile_context.new_page()
    yield page
    page.close()


@pytest.fixture
def api_request_context(playwright_instance: Playwright, api_base_url):
    """Playwright API testing context — for data setup/cleanup via API."""
    request_context = playwright_instance.request.new_context(
        base_url=api_base_url
    )
    yield request_context
    request_context.dispose()


@pytest.fixture
def base_url(request: pytest.FixtureRequest):
    """Base URL for the frontend application."""
    return request.config.getoption("--baseurl") or os.environ.get("FRONTEND_URL", "http://localhost:5173")


@pytest.fixture
def api_base_url(request: pytest.FixtureRequest):
    """Base URL for the backend API."""
    return os.environ.get("BASE_URL", "http://localhost:8088")


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Set test result so fixtures can access it."""
    outcome = yield
    report = outcome.get_result()
    setattr(item, "rep_" + report.when, report)
