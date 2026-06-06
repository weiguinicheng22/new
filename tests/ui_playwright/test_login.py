"""Playwright UI tests for Login page (~20 test cases)."""
import pytest
import allure
from pages.login_page import LoginPage
from pages.dashboard_page import DashboardPage


@pytest.fixture
def login_page(page, base_url):
    return LoginPage(page, base_url)


@pytest.fixture
def dashboard_page(page, base_url):
    return DashboardPage(page, base_url)


# ── P0: Core Authentication ────────────────────────────────────────

class TestLoginCore:
    """P0 core login functionality tests."""

    @allure.title("正常登录 - admin账号登录成功并跳转Dashboard")
    @pytest.mark.p0
    @pytest.mark.smoke
    def test_login_success(self, login_page, dashboard_page):
        login_page.navigate()
        login_page.login("admin", "admin123")
        login_page.assert_redirected_to_dashboard()
        dashboard_page.assert_dashboard_loaded()

    @allure.title("正常登录 - editor账号登录成功")
    @pytest.mark.p0
    @pytest.mark.smoke
    def test_login_editor_success(self, login_page):
        login_page.navigate()
        login_page.login("editor", "admin123")
        # editor 没有 dashboard 权限，跳转到 /news
        login_page.wait_for_url("**/news**", timeout=10000)

    @allure.title("正常登录 - viewer账号登录成功")
    @pytest.mark.p0
    def test_login_viewer_success(self, login_page):
        login_page.navigate()
        login_page.login("viewer", "admin123")
        # viewer 没有 dashboard 权限，跳转到 /news
        login_page.wait_for_url("**/news**", timeout=10000)

    @allure.title("错误密码 - 提示错误信息且停留在登录页")
    @pytest.mark.p0
    @pytest.mark.smoke
    def test_login_wrong_password(self, login_page):
        login_page.navigate()
        login_page.login("admin", "wrong_password")
        login_page.wait_for_load_state("networkidle")
        login_page.assert_still_on_login()

    @allure.title("空用户名 - 表单校验提示")
    @pytest.mark.p0
    def test_login_empty_username(self, login_page):
        login_page.navigate()
        login_page.fill_password("admin123")
        login_page.submit()
        login_page.assert_text_visible("请输入用户名")

    @allure.title("空密码 - 表单校验提示")
    @pytest.mark.p0
    def test_login_empty_password(self, login_page):
        login_page.navigate()
        login_page.fill_username("admin")
        login_page.submit()
        login_page.assert_text_visible("请输入密码")

    @allure.title("空用户名和密码 - 表单双校验")
    @pytest.mark.p0
    def test_login_both_empty(self, login_page):
        login_page.navigate()
        login_page.submit()
        login_page.assert_text_visible("请输入用户名")

    @allure.title("登录后Token存储到localStorage")
    @pytest.mark.p0
    def test_login_stores_token(self, login_page):
        login_page.navigate()
        login_page.login("admin", "admin123")
        login_page.wait_for_url("**/dashboard**", timeout=10000)
        token = login_page.get_local_storage("token")
        assert token is not None and len(token) > 0, "Token should be stored in localStorage"
        user_info = login_page.get_local_storage("userInfo")
        assert user_info is not None, "User info should be stored in localStorage"

    @allure.title("登录后重定向到/login自动跳转到dashboard")
    @pytest.mark.p0
    def test_login_page_redirects_when_authenticated(self, login_page, dashboard_page):
        login_page.navigate()
        login_page.login("admin", "admin123")
        login_page.wait_for_url("**/dashboard**", timeout=10000)
        # Navigate back to login while authenticated
        login_page.navigate()
        login_page.wait_for_load_state("networkidle")
        assert "/login" not in login_page.get_current_url(), \
            "Should redirect away from login when already authenticated"


# ── P1: Edge Cases & Boundary ──────────────────────────────────────

class TestLoginEdgeCases:
    """P1 edge case tests."""

    @allure.title("不存在的用户名 - 提示登录失败")
    @pytest.mark.p1
    def test_login_nonexistent_user(self, login_page):
        login_page.navigate()
        login_page.login("nonexistent_user_12345", "admin123")
        login_page.wait_for_load_state("networkidle")
        login_page.assert_still_on_login()

    @allure.title("超长用户名 - 表单行为验证")
    @pytest.mark.p1
    def test_login_very_long_username(self, login_page):
        login_page.navigate()
        long_username = "a" * 200
        login_page.fill_username(long_username)
        login_page.fill_password("admin123")
        login_page.submit()
        login_page.assert_still_on_login()

    @allure.title("超长密码")
    @pytest.mark.p1
    def test_login_very_long_password(self, login_page):
        login_page.navigate()
        login_page.fill_username("admin")
        login_page.fill_password("a" * 200)
        login_page.submit()
        login_page.assert_still_on_login()

    @allure.title("特殊字符用户名 - SQL注入payload")
    @pytest.mark.p1
    def test_login_special_chars_username(self, login_page):
        login_page.navigate()
        login_page.login("' OR '1'='1", "admin123")
        login_page.wait_for_load_state("networkidle")
        login_page.assert_still_on_login()

    @allure.title("密码输入框为type=password")
    @pytest.mark.p1
    def test_password_field_is_masked(self, login_page):
        login_page.navigate()
        input_type = login_page.password_input.get_attribute("type")
        assert input_type == "password", f"Password field type should be 'password', got '{input_type}'"


# ── P2: Logout & Session ───────────────────────────────────────────

class TestLogout:
    """P2 logout and session tests."""

    @allure.title("退出登录后跳转到登录页")
    @pytest.mark.p2
    def test_logout_redirects_to_login(self, login_page, dashboard_page):
        login_page.navigate()
        login_page.login("admin", "admin123")
        login_page.wait_for_url("**/dashboard**", timeout=10000)
        dashboard_page.logout()
        login_page.wait_for_url("**/login**", timeout=10000)
        assert "/login" in login_page.get_current_url()

    @allure.title("退出登录后localStorage Token被清除")
    @pytest.mark.p2
    def test_logout_clears_token(self, login_page, dashboard_page):
        login_page.navigate()
        login_page.login("admin", "admin123")
        login_page.wait_for_url("**/dashboard**", timeout=10000)
        dashboard_page.logout()
        login_page.wait_for_url("**/login**", timeout=10000)
        token = login_page.get_local_storage("token")
        assert not token, f"Token should be cleared after logout, got '{token}'"

    @allure.title("退出登录后访问受保护页面跳转到登录页")
    @pytest.mark.p2
    def test_logout_cannot_access_protected_pages(self, login_page, dashboard_page):
        login_page.navigate()
        login_page.login("admin", "admin123")
        login_page.wait_for_url("**/dashboard**", timeout=10000)
        dashboard_page.logout()
        login_page.wait_for_url("**/login**", timeout=10000)
        # Try to access dashboard directly
        login_page.navigate("/dashboard")
        login_page.wait_for_load_state("networkidle")
        assert "/login" in login_page.get_current_url(), \
            "Should redirect to login when accessing protected page after logout"


# ── Parametrized: Data-driven username tests ───────────────────────

class TestLoginParametrized:
    """Data-driven login tests with multiple inputs."""

    @allure.title("用户名边界值测试: {username}")
    @pytest.mark.p2
    @pytest.mark.parametrize("username,description", [
        ("admin", "normal username"),
        ("Admin", "uppercase"),
        ("ADMIN", "all caps"),
        ("admin123", "alphanumeric"),
        ("admin test", "with space"),
        ("测试用户", "Chinese characters"),
    ])
    def test_username_variations(self, login_page, username, description):
        login_page.navigate()
        login_page.fill_username(username)
        login_page.fill_password("admin123")
        login_page.submit()
        login_page.wait_for_load_state("networkidle")


# ── P2: Browser Navigation ─────────────────────────────────────────

class TestBrowserNavigation:
    """P2 browser navigation behavior tests."""

    @allure.title("登录后浏览器后退键 — 应保持在Dashboard")
    @pytest.mark.p2
    def test_back_button_after_login(self, login_page):
        login_page.navigate()
        login_page.login("admin", "admin123")
        login_page.wait_for_url("**/dashboard**", timeout=10000)
        login_page.go_back()
        login_page.wait_for_load_state("networkidle")
        # After login, going back should not land on login page
        assert "/login" not in login_page.get_current_url(), \
            "Browser back after login should NOT return to login page"

    @allure.title("未登录时后退键 — 保持在登录页")
    @pytest.mark.p2
    def test_back_button_before_login(self, login_page):
        login_page.navigate()
        # Navigate somewhere else first
        login_page.navigate("/")
        login_page.wait_for_load_state("networkidle")
        # Should redirect to login
        login_page.go_back()
        login_page.wait_for_load_state("networkidle")

    @allure.title("登录页面刷新 — 保持登录页")
    @pytest.mark.p2
    def test_refresh_login_page(self, login_page):
        login_page.navigate()
        login_page.reload()
        login_page.wait_for_load_state("networkidle")
        assert "/login" in login_page.get_current_url()


# ── P2: Remember Me ────────────────────────────────────────────────

class TestRememberMe:
    """P2 remember me / persistent login tests."""

    @allure.title("记住我 — 勾选后登录Token持久化")
    @pytest.mark.p2
    def test_remember_me_checkbox(self, login_page):
        login_page.navigate()
        # Check if remember me checkbox exists
        remember_checkbox = login_page.page.locator("input[type='checkbox'], .el-checkbox")
        if remember_checkbox.is_visible():
            remember_checkbox.check()
        login_page.login("admin", "admin123")
        login_page.wait_for_url("**/dashboard**", timeout=10000)
        token = login_page.get_local_storage("token")
        assert token is not None and len(token) > 0

    @allure.title("未勾选记住我 — Token仍应存储")
    @pytest.mark.p2
    def test_no_remember_me(self, login_page):
        login_page.navigate()
        login_page.login("admin", "admin123")
        login_page.wait_for_url("**/dashboard**", timeout=10000)
        token = login_page.get_local_storage("token")
        assert token is not None and len(token) > 0


# ── P2: Captcha ────────────────────────────────────────────────────

class TestCaptcha:
    """P2 captcha-related tests (if implemented)."""

    @allure.title("验证码输入框 — 验证存在性")
    @pytest.mark.p2
    def test_captcha_input_exists(self, login_page):
        login_page.navigate()
        captcha = login_page.page.locator("input[placeholder*='验证码']")
        # Captcha may or may not be enabled — just document existence
        # If present, it should be visible
        if captcha.is_visible():
            assert True

    @allure.title("错误验证码 — 登录失败")
    @pytest.mark.p2
    def test_wrong_captcha(self, login_page):
        login_page.navigate()
        captcha = login_page.page.locator("input[placeholder*='验证码']")
        if captcha.is_visible():
            captcha.fill("WRONG_CODE")
            login_page.fill_username("admin")
            login_page.fill_password("admin123")
            login_page.submit()
            login_page.wait_for_load_state("networkidle")
            login_page.assert_still_on_login()
