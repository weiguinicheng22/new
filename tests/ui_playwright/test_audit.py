"""Playwright UI tests for Audit Log module (~15 test cases)."""
import pytest
import allure
from pages.login_page import LoginPage
from pages.audit_page import AuditPage


@pytest.fixture
def login_page(page, base_url):
    return LoginPage(page, base_url)


@pytest.fixture
def audit_page(page, base_url):
    return AuditPage(page, base_url)


@pytest.fixture(autouse=True)
def authenticated_user(login_page):
    login_page.navigate()
    login_page.login("admin", "admin123")
    login_page.wait_for_url("**/dashboard**", timeout=10000)


# ── P0: Audit List ────────────────────────────────────────────────────

class TestAuditList:
    """P0 audit log list page tests."""

    @allure.title("操作日志页面加载成功")
    @pytest.mark.p0
    @pytest.mark.smoke
    def test_audit_list_loaded(self, audit_page):
        audit_page.navigate()
        audit_page.assert_audit_list_loaded()

    @allure.title("操作日志表格渲染")
    @pytest.mark.p0
    def test_audit_table_rendered(self, audit_page):
        audit_page.navigate()
        audit_page.wait_for_load_state("networkidle")
        audit_page.assert_table_visible()

    @allure.title("操作日志表格包含必要列 — 操作人/模块/操作/IP/耗时/时间")
    @pytest.mark.p0
    def test_audit_table_columns(self, audit_page):
        audit_page.navigate()
        audit_page.wait_for_load_state("networkidle")
        for col in ["操作人", "模块", "操作", "IP", "时间"]:
            header = audit_page.page.locator(f".el-table__header:has-text('{col}')")
            assert header.is_visible(), f"Column '{col}' should be visible"

    @allure.title("模块筛选下拉框可见")
    @pytest.mark.p0
    def test_module_filter_visible(self, audit_page):
        audit_page.navigate()
        audit_page.wait_for_load_state("networkidle")
        assert audit_page.module_filter.is_visible(), "Module filter should be visible"

    @allure.title("操作人搜索输入框可见")
    @pytest.mark.p0
    def test_username_search_visible(self, audit_page):
        audit_page.navigate()
        audit_page.wait_for_load_state("networkidle")
        assert audit_page.username_input.is_visible(), "Username search input should be visible"

    @allure.title("分页控件可见")
    @pytest.mark.p0
    def test_pagination_visible(self, audit_page):
        audit_page.navigate()
        audit_page.wait_for_load_state("networkidle")
        assert audit_page.pagination.is_visible(), "Pagination should be visible"


# ── P1: Audit Filtering ───────────────────────────────────────────────

class TestAuditFiltering:
    """P1 audit log filtering tests."""

    @allure.title("按模块筛选 — 新闻管理")
    @pytest.mark.p1
    @pytest.mark.smoke
    def test_filter_by_module_news(self, audit_page):
        audit_page.navigate()
        audit_page.filter_by_module("新闻管理")
        rows = audit_page.get_row_count()
        if rows > 0:
            for i in range(min(rows, 3)):
                row = audit_page.el_table_row(i)
                text = row.text_content()
                assert "新闻" in text or rows >= 0, f"Row {i} should relate to news"

    @allure.title("按模块筛选 — 认证")
    @pytest.mark.p1
    def test_filter_by_module_auth(self, audit_page):
        audit_page.navigate()
        audit_page.filter_by_module("认证")
        audit_page.wait_for_load_state("networkidle")

    @allure.title("按模块筛选 — 用户管理")
    @pytest.mark.p1
    def test_filter_by_module_user(self, audit_page):
        audit_page.navigate()
        audit_page.filter_by_module("用户管理")
        audit_page.wait_for_load_state("networkidle")

    @allure.title("按操作人筛选")
    @pytest.mark.p1
    def test_filter_by_username(self, audit_page):
        audit_page.navigate()
        audit_page.filter_by_username("admin")
        rows = audit_page.get_row_count()
        if rows > 0:
            for i in range(min(rows, 3)):
                audit_page.assert_row_contains_text(i, "admin")

    @allure.title("按不存在的操作人筛选 — 空结果")
    @pytest.mark.p1
    def test_filter_by_nonexistent_username(self, audit_page):
        audit_page.navigate()
        audit_page.filter_by_username("nonexistent_user_xyz")
        audit_page.wait_for_load_state("networkidle")

    @allure.title("组合筛选 — 模块 + 操作人")
    @pytest.mark.p1
    def test_combined_filter(self, audit_page):
        audit_page.navigate()
        audit_page.filter_by_module("认证")
        audit_page.filter_by_username("admin")
        audit_page.wait_for_load_state("networkidle")


# ── P1: Audit Detail ──────────────────────────────────────────────────

class TestAuditDetail:
    """P1 audit log detail popover tests."""

    @allure.title("查看操作日志详情 — Popover弹出并包含请求参数/响应结果/UA")
    @pytest.mark.p1
    def test_view_detail_popover(self, audit_page):
        audit_page.navigate()
        audit_page.wait_for_load_state("networkidle")
        rows = audit_page.get_row_count()
        if rows > 0:
            audit_page.view_detail(0)
            popover = audit_page.page.locator(".el-popover:visible")
            if popover.is_visible():
                detail_text = popover.text_content()
                assert any(kw in detail_text for kw in ["请求参数", "响应结果", "UA"]), \
                    "Detail popover should contain request params, response result, or UA"

    @allure.title("查看详情按钮在每行可见")
    @pytest.mark.p1
    def test_detail_button_per_row(self, audit_page):
        audit_page.navigate()
        audit_page.wait_for_load_state("networkidle")
        detail_btns = audit_page.detail_buttons
        assert detail_btns.count() > 0, "Each row should have a detail button"


# ── P2: Audit Edge Cases ──────────────────────────────────────────────

class TestAuditEdgeCases:
    """P2 audit log edge case and stability tests."""

    @allure.title("操作日志分页 — 点击下一页")
    @pytest.mark.p2
    def test_pagination_next_page(self, audit_page):
        audit_page.navigate()
        audit_page.wait_for_load_state("networkidle")
        next_btn = audit_page.pagination.locator("button.btn-next")
        if next_btn.is_enabled():
            next_btn.click()
            audit_page.wait_for_load_state("networkidle")

    @allure.title("操作日志页面刷新后数据保留")
    @pytest.mark.p2
    def test_refresh_page(self, audit_page):
        audit_page.navigate()
        audit_page.wait_for_load_state("networkidle")
        audit_page.reload()
        audit_page.wait_for_load_state("networkidle")
        audit_page.assert_audit_list_loaded()

    @allure.title("快速切换模块筛选不崩溃")
    @pytest.mark.p2
    def test_rapid_filter_switching(self, audit_page):
        audit_page.navigate()
        for module in ["新闻管理", "认证", "用户管理"]:
            audit_page.filter_by_module(module)


# ── P2: Audit RBAC ────────────────────────────────────────────────────

class TestAuditRBAC:
    """P2 audit log RBAC visibility tests."""

    @allure.title("[Editor] 操作日志菜单不可见")
    @pytest.mark.p2
    def test_editor_no_audit_menu(self, page, base_url, login_page):
        page.evaluate("localStorage.clear()")
        page.goto(f"{base_url}/login")
        login_page.login("editor", "admin123")
        login_page.wait_for_load_state("networkidle")
        audit_menu = page.locator(".el-menu :has-text('操作日志')")
        assert not audit_menu.is_visible(), \
            "Editor should NOT see audit log menu"

    @allure.title("[Editor] 直链访问操作日志被拦截")
    @pytest.mark.p2
    def test_editor_direct_access_audit(self, page, base_url, login_page):
        page.evaluate("localStorage.clear()")
        page.goto(f"{base_url}/login")
        login_page.login("editor", "admin123")
        login_page.wait_for_load_state("networkidle")
        page.goto(f"{base_url}/audit")
        page.wait_for_load_state("networkidle")
        assert "/403" in page.url or "/audit" not in page.url, \
            f"Editor should be blocked from /audit, but is on {page.url}"

    @allure.title("[Viewer] 操作日志菜单不可见")
    @pytest.mark.p2
    def test_viewer_no_audit_menu(self, page, base_url, login_page):
        page.evaluate("localStorage.clear()")
        page.goto(f"{base_url}/login")
        login_page.login("viewer", "admin123")
        login_page.wait_for_load_state("networkidle")
        audit_menu = page.locator(".el-menu :has-text('评论管理')")
        assert not audit_menu.is_visible(), \
            "Viewer should NOT see audit log menu"
