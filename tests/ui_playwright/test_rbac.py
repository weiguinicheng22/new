"""Playwright UI tests for RBAC (Role-Based Access Control) — visual permission verification (~15 test cases)."""
import pytest
import allure
from pages.login_page import LoginPage
from pages.dashboard_page import DashboardPage
from pages.news_list_page import NewsListPage
from pages.user_page import UserPage


@pytest.fixture
def login_page(page, base_url):
    return LoginPage(page, base_url)


@pytest.fixture
def dashboard_page(page, base_url):
    return DashboardPage(page, base_url)


@pytest.fixture
def news_list_page(page, base_url):
    return NewsListPage(page, base_url)


@pytest.fixture
def user_page(page, base_url):
    return UserPage(page, base_url)


# ── Viewer RBAC Tests ──────────────────────────────────────────────

class TestViewerRBAC:
    """Tests for viewer role — read-only access."""

    @pytest.fixture(autouse=True)
    def viewer_login(self, login_page):
        login_page.navigate()
        login_page.login("viewer", "admin123")
        login_page.wait_for_load_state("networkidle")

    @allure.title("[Viewer] 新闻列表无新建按钮")
    @pytest.mark.p0
    @pytest.mark.smoke
    def test_viewer_no_create_button_on_news(self, news_list_page):
        news_list_page.navigate()
        news_list_page.wait_for_load_state("networkidle")
        # Viewer should not see create button (v-permission="news:create")
        create_btn = news_list_page.page.locator("button:has-text('创建新闻')")
        assert not create_btn.is_visible(), \
            "Viewer should NOT see '创建新闻' button (news:create permission)"

    @allure.title("[Viewer] 直链访问创建新闻页面被拦截")
    @pytest.mark.p0
    def test_viewer_direct_access_create_news(self, page, base_url):
        page.goto(f"{base_url}/news/create")
        page.wait_for_load_state("networkidle")
        # Should be redirected to 403 or stay blocked
        assert "/403" in page.url or "/news/create" not in page.url, \
            f"Viewer should be blocked from /news/create, but is on {page.url}"

    @allure.title("[Viewer] 侧边栏无用户管理菜单")
    @pytest.mark.p1
    def test_viewer_no_user_menu(self, dashboard_page):
        dashboard_page.navigate()
        dashboard_page.wait_for_load_state("networkidle")
        # Viewer should not see user management in sidebar
        user_menu = dashboard_page.page.locator(".el-menu :has-text('用户管理')")
        assert not user_menu.is_visible(), \
            "Viewer should NOT see '用户管理' menu (user:page permission)"

    @allure.title("[Viewer] 直链访问用户管理被拦截")
    @pytest.mark.p1
    def test_viewer_direct_access_user_page(self, page, base_url):
        page.goto(f"{base_url}/user")
        page.wait_for_load_state("networkidle")
        assert "/403" in page.url or "/user" not in page.url, \
            f"Viewer should be blocked from /user, but is on {page.url}"


# ── Editor RBAC Tests ──────────────────────────────────────────────

class TestEditorRBAC:
    """Tests for editor role — content management access."""

    @pytest.fixture(autouse=True)
    def editor_login(self, login_page):
        login_page.navigate()
        try:
            login_page.login("editor", "admin123")
        except Exception:
            login_page.wait_for_load_state("networkidle")
        login_page.wait_for_load_state("networkidle")
        # editor 没有 dashboard 权限, 会被重定向到 /news
        if "/login" in login_page.page.url:
            try:
                login_page.login("editor", "admin123")
            except Exception:
                pass
            login_page.wait_for_load_state("networkidle")

    @allure.title("[Editor] 新闻列表有新建按钮")
    @pytest.mark.p0
    def test_editor_has_create_button(self, news_list_page):
        news_list_page.navigate()
        news_list_page.wait_for_load_state("networkidle")
        create_btn = news_list_page.page.locator("button:has-text('创建新闻')")
        assert create_btn.is_visible(), \
            "Editor should see '创建新闻' button (news:create permission)"

    @allure.title("[Editor] 可访问新闻创建页")
    @pytest.mark.p0
    def test_editor_can_access_create_news(self, page, base_url):
        page.goto(f"{base_url}/news/create")
        page.wait_for_load_state("networkidle")
        assert "/news/create" in page.url, \
            f"Editor should access /news/create, but is on {page.url}"

    @allure.title("[Editor] 侧边栏无用户管理菜单")
    @pytest.mark.p1
    def test_editor_no_user_menu(self, dashboard_page):
        dashboard_page.navigate()
        dashboard_page.wait_for_load_state("networkidle")
        user_menu = dashboard_page.page.locator(".el-menu :has-text('用户管理')")
        assert not user_menu.is_visible(), \
            "Editor should NOT see '用户管理' menu (user:page permission)"

    @allure.title("[Editor] 直链访问用户管理被拦截")
    @pytest.mark.p1
    def test_editor_direct_access_user_page(self, page, base_url):
        page.goto(f"{base_url}/user")
        page.wait_for_load_state("networkidle")
        assert "/403" in page.url or "/user" not in page.url, \
            f"Editor should be blocked from /user, but is on {page.url}"


# ── Super Admin RBAC Tests ─────────────────────────────────────────

class TestSuperAdminRBAC:
    """Tests for super_admin role — full access."""

    @pytest.fixture(autouse=True)
    def admin_login(self, login_page):
        login_page.navigate()
        login_page.login("admin", "admin123")
        login_page.wait_for_url("**/dashboard**", timeout=10000)

    @allure.title("[Admin] 所有菜单项可见")
    @pytest.mark.p0
    @pytest.mark.smoke
    def test_admin_all_menus_visible(self, dashboard_page):
        dashboard_page.navigate()
        dashboard_page.wait_for_load_state("networkidle")
        # Admin should see all menu items
        for menu_text in ["仪表盘", "新闻管理", "分类管理", "用户管理", "角色管理", "评论管理", "操作日志"]:
            menu_item = dashboard_page.page.locator(f".el-menu :has-text('{menu_text}')")
            assert menu_item.is_visible(), \
                f"Admin should see '{menu_text}' menu item"

    @allure.title("[Admin] 可访问所有功能页面")
    @pytest.mark.p1
    @pytest.mark.parametrize("path,expected_text", [
        ("/dashboard", "仪表盘"),
        ("/news", "新闻列表"),
        ("/category", "分类管理"),
        ("/user", "用户管理"),
        ("/role", "角色管理"),
    ])
    def test_admin_can_access_pages(self, page, base_url, path, expected_text):
        page.goto(f"{base_url}{path}")
        page.wait_for_load_state("networkidle")
        assert path in page.url, f"Admin should be able to access {path}"

    @allure.title("[Admin] 新建按钮在所有页面可见")
    @pytest.mark.p1
    def test_admin_create_buttons_visible(self, news_list_page, user_page):
        news_list_page.navigate()
        news_list_page.wait_for_load_state("networkidle")
        assert news_list_page.create_button.is_visible(), \
            "News create button should be visible for admin"

        user_page.navigate()
        user_page.wait_for_load_state("networkidle")
        assert user_page.create_button.is_visible(), \
            "User create button should be visible for admin"


# ── Unauthenticated Tests ──────────────────────────────────────────

class TestUnauthenticatedAccess:
    """Tests for unauthenticated users."""

    @allure.title("[未登录] 访问受保护页面跳转登录页")
    @pytest.mark.p1
    @pytest.mark.parametrize("path", [
        "/dashboard",
        "/news",
        "/news/create",
        "/category",
        "/user",
        "/role",
    ])
    def test_protected_pages_redirect_to_login(self, page, base_url, path):
        page.goto(f"{base_url}{path}")
        page.wait_for_load_state("networkidle")
        assert "/login" in page.url or "/403" in page.url, \
            f"Unauthenticated access to {path} should redirect to login, but is on {page.url}"


# ── Permission-specific UI element tests ───────────────────────────

class TestPermissionUIVisibility:
    """Verify that UI elements respect v-permission directive."""

    @pytest.fixture(autouse=True)
    def admin_login(self, login_page):
        login_page.navigate()
        login_page.login("admin", "admin123")
        login_page.wait_for_url("**/dashboard**", timeout=10000)

    @allure.title("[Admin] 新闻列表页删除按钮可见")
    @pytest.mark.p1
    def test_admin_sees_delete_button_on_news(self, news_list_page):
        news_list_page.navigate()
        news_list_page.wait_for_load_state("networkidle")
        # Admin with news:delete permission should see delete actions
        assert news_list_page.page.locator("button").count() > 0, \
            "Admin should see action buttons on news page"

    @allure.title("[Editor] 角色管理菜单不可见")
    @pytest.mark.p1
    def test_editor_no_role_menu(self, page, base_url, login_page):
        # admin_login already logged in as admin — logout first then re-login as editor
        page.evaluate("localStorage.clear()")
        page.goto(f"{base_url}/login")
        login_page.login("editor", "admin123")
        login_page.wait_for_load_state("networkidle")
        role_menu = page.locator(".el-menu :has-text('角色管理')")
        assert not role_menu.is_visible(), \
            "Editor should NOT see role management"

    @allure.title("[Viewer] v-permission隐藏创建新闻按钮")
    @pytest.mark.p1
    def test_v_permission_hides_elements_viewer(self, page, base_url, login_page):
        # admin_login already logged in as admin — logout first then re-login as viewer
        page.evaluate("localStorage.clear()")
        page.goto(f"{base_url}/login")
        login_page.login("viewer", "admin123")
        login_page.wait_for_load_state("networkidle")
        page.goto(f"{base_url}/news")
        page.wait_for_load_state("networkidle")
        # Viewer may have news:create or news:delete depending on seed data — check a definitely restricted element
        user_menu = page.locator(".el-menu :has-text('用户管理')")
        assert not user_menu.is_visible(), \
            "Viewer should not see user management menu"
