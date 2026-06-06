"""Global test fixtures for the entire test suite."""
import pytest
import os
import allure


def pytest_configure(config):
    """Configure Allure reporting - only set if ALLURE_RESULTS_DIR is defined."""
    allure_dir = os.environ.get("ALLURE_RESULTS_DIR")
    if allure_dir:
        config.option.allure_report_dir = allure_dir


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Attach extra info to Allure report on test failure."""
    outcome = yield
    report = outcome.get_result()
    if report.when == "call" and report.failed:
        if "admin_client" in item.fixturenames:
            pass


@pytest.fixture(scope="session")
def base_url():
    """Base URL for the backend API."""
    return os.environ.get("BASE_URL", "http://localhost:8088")


@pytest.fixture(scope="session")
def db_config():
    """Database configuration for test data setup/teardown."""
    return {
        "host": os.environ.get("DB_HOST", "localhost"),
        "port": int(os.environ.get("DB_PORT", "3306")),
        "user": os.environ.get("DB_USER", "root"),
        "password": os.environ.get("DB_PASSWORD", "123456"),
        "database": os.environ.get("DB_NAME", "news_system"),
        "charset": "utf8mb4",
    }
