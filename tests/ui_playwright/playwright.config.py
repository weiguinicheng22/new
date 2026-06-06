"""Playwright global configuration for UI automation tests."""
import os
import pytest


def pytest_addoption(parser):
    parser.addoption("--browser", default="chromium", choices=["chromium", "firefox", "webkit"],
                     help="Browser to run tests against")
    parser.addoption("--headed", action="store_true", default=False,
                     help="Run browser in headed mode")
    parser.addoption("--slowmo", type=int, default=0,
                     help="Slow down Playwright operations by N milliseconds")
    parser.addoption("--video", default="off", choices=["on", "off", "retain-on-failure"],
                     help="Video recording mode")
    parser.addoption("--baseurl", default=None,
                     help="Override base URL for frontend")


def pytest_configure(config):
    base_url = config.getoption("--baseurl") or os.environ.get("FRONTEND_URL", "http://localhost:5173")
    allure_dir = os.environ.get("ALLURE_RESULTS_DIR", "reports/allure-results")

    config.option.allure_report_dir = allure_dir

    setattr(config.option, "playwright_base_url", base_url)
    setattr(config.option, "playwright_browser", config.getoption("--browser"))
    setattr(config.option, "playwright_headed", config.getoption("--headed"))
    setattr(config.option, "playwright_slowmo", config.getoption("--slowmo"))
    setattr(config.option, "playwright_video", config.getoption("--video"))
