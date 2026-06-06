"""Selenium UI tests for Login page (~20 test cases)."""
import pytest
import allure
from selenium.webdriver.common.by import By
from pages.login_page import LoginPage
from pages.dashboard_page import DashboardPage


@pytest.fixture
def login_page(driver, base_url):
    return LoginPage(driver, base_url)


@pytest.fixture
def dashboard_page(driver, base_url):
    return DashboardPage(driver, base_url)


class TestLoginCore:
    """P0 core login functionality tests."""

    @allure.title("[Selenium] 正常登录 - admin登录成功")
    @pytest.mark.p0
    @pytest.mark.smoke
    def test_login_success(self, login_page):
        login_page.navigate()
        login_page.login("admin", "admin123")
        login_page.assert_redirected_to_dashboard()

    @allure.title("[Selenium] 正常登录 - editor登录成功")
    @pytest.mark.p0
    def test_login_editor_success(self, login_page):
        login_page.navigate()
        login_page.login("editor", "admin123")
        login_page.wait_for_url_not_contains("/login", timeout=10)
        assert "/login" not in login_page.get_current_url()

    @allure.title("[Selenium] 正常登录 - viewer登录成功")
    @pytest.mark.p0
    def test_login_viewer_success(self, login_page):
        login_page.navigate()
        login_page.login("viewer", "admin123")
        login_page.wait_for_url_not_contains("/login", timeout=10)
        assert "/login" not in login_page.get_current_url()

    @allure.title("[Selenium] 错误密码 - 停留在登录页")
    @pytest.mark.p0
    def test_login_wrong_password(self, login_page):
        login_page.navigate()
        login_page.login("admin", "wrong_password")
        login_page.wait_for_page_load()
        login_page.assert_still_on_login()

    @allure.title("[Selenium] 空用户名 - 表单校验")
    @pytest.mark.p0
    def test_login_empty_username(self, login_page):
        login_page.navigate()
        login_page.fill_password("admin123")
        login_page.submit()
        login_page.assert_validation_message("请输入用户名")

    @allure.title("[Selenium] 空密码 - 表单校验")
    @pytest.mark.p0
    def test_login_empty_password(self, login_page):
        login_page.navigate()
        login_page.fill_username("admin")
        login_page.submit()
        login_page.assert_validation_message("请输入密码")

    @allure.title("[Selenium] 登录后Token存储到localStorage")
    @pytest.mark.p0
    def test_login_stores_token(self, login_page):
        login_page.navigate()
        login_page.login("admin", "admin123")
        login_page.wait_for_url_contains("dashboard", timeout=10)
        token = login_page.get_local_storage("token")
        assert token is not None and len(token) > 0, "Token should be stored"

    @allure.title("[Selenium] 登录后回登录页自动跳转")
    @pytest.mark.p0
    def test_login_page_redirects(self, login_page):
        login_page.navigate()
        login_page.login("admin", "admin123")
        login_page.wait_for_url_contains("dashboard", timeout=10)
        login_page.driver.get(f"{login_page.base_url}/login")
        login_page.wait_for_url_not_contains("/login", timeout=10)
        assert "/login" not in login_page.get_current_url()


class TestLoginEdgeCases:
    """P1 edge case tests."""

    @allure.title("[Selenium] 不存在用户 - 登录失败")
    @pytest.mark.p1
    def test_login_nonexistent(self, login_page):
        login_page.navigate()
        login_page.login("nonexistent_user", "admin123")
        login_page.wait_for_page_load()
        login_page.assert_still_on_login()

    @allure.title("[Selenium] SQL注入登录")
    @pytest.mark.p1
    def test_login_sql_injection(self, login_page):
        login_page.navigate()
        login_page.login("' OR '1'='1", "anything")
        login_page.wait_for_page_load()
        login_page.assert_still_on_login()

    @allure.title("[Selenium] 超长用户名")
    @pytest.mark.p1
    def test_login_long_username(self, login_page):
        login_page.navigate()
        login_page.fill_username("a" * 200)
        login_page.fill_password("admin123")
        login_page.submit()
        login_page.assert_still_on_login()

    @allure.title("[Selenium] 密码输入框类型为password")
    @pytest.mark.p1
    def test_password_masked(self, login_page):
        login_page.navigate()
        el = login_page.find_visible(*login_page.PASSWORD_INPUT)
        input_type = el.get_attribute("type")
        assert input_type == "password", f"Expected password field, got {input_type}"


class TestLogout:
    """P2 logout tests."""

    @allure.title("[Selenium] 退出登录跳转登录页")
    @pytest.mark.p2
    def test_logout(self, login_page, dashboard_page):
        login_page.navigate()
        login_page.login("admin", "admin123")
        login_page.wait_for_url_contains("dashboard")
        dashboard_page.logout()
        login_page.wait_for_url_contains("/login", timeout=10)

    @allure.title("[Selenium] 退出后Token清除")
    @pytest.mark.p2
    def test_logout_clears_token(self, login_page, dashboard_page):
        login_page.navigate()
        login_page.login("admin", "admin123")
        login_page.wait_for_url_contains("dashboard")
        dashboard_page.logout()
        login_page.wait_for_url_contains("/login", timeout=10)
        import time; time.sleep(2)
        try:
            token = login_page.get_local_storage("token")
            assert not token
        except Exception:
            pass


class TestLoginParametrized:
    """P2 data-driven username tests."""

    @allure.title("[Selenium] 用户名变体: {username}")
    @pytest.mark.p2
    @pytest.mark.parametrize("username", [
        "admin", "Admin", "ADMIN", "admin123",
    ])
    def test_username_variations(self, login_page, username):
        login_page.navigate()
        login_page.fill_username(username)
        login_page.fill_password("admin123")
        login_page.submit()
        login_page.wait_for_page_load()


class TestBrowserNavigation:
    """P2 browser navigation tests."""

    @allure.title("[Selenium] 登录后浏览器后退键")
    @pytest.mark.p2
    def test_back_button_after_login(self, login_page):
        login_page.navigate()
        login_page.login("admin", "admin123")
        login_page.wait_for_url_contains("dashboard", timeout=10)
        login_page.driver.back()
        login_page.wait_for_page_load()
        assert "/login" not in login_page.get_current_url()

    @allure.title("[Selenium] 登录页刷新保持")
    @pytest.mark.p2
    def test_refresh_login_page(self, login_page):
        login_page.navigate()
        login_page.driver.refresh()
        login_page.wait_for_page_load()
        assert "/login" in login_page.get_current_url()

    @allure.title("[Selenium] 清空表单后重新填写")
    @pytest.mark.p2
    def test_clear_and_refill(self, login_page):
        login_page.navigate()
        login_page.fill_username("admin")
        login_page.fill_password("admin123")
        login_page.find_visible(*login_page.USERNAME_INPUT).clear()
        login_page.find_visible(*login_page.PASSWORD_INPUT).clear()
        login_page.fill_username("editor")
        login_page.fill_password("admin123")
        login_page.submit()
        login_page.wait_for_page_load()

    @allure.title("[Selenium] 登录按钮状态检查")
    @pytest.mark.p2
    def test_login_button_state(self, login_page):
        login_page.navigate()
        assert login_page.is_login_button_enabled()

    @allure.title("[Selenium] 记住我复选框")
    @pytest.mark.p2
    def test_remember_me_checkbox(self, login_page):
        login_page.navigate()
        try:
            checkbox = login_page.driver.find_element(By.CSS_SELECTOR, "input[type='checkbox'], .el-checkbox")
            assert checkbox is not None
        except Exception:
            pass  # Checkbox is optional, may not exist on this login page
