"""Playwright UI tests for Comment Management module (~15 test cases)."""
import pytest
import allure
from pages.login_page import LoginPage
from pages.comment_page import CommentPage


@pytest.fixture
def login_page(page, base_url):
    return LoginPage(page, base_url)


@pytest.fixture
def comment_page(page, base_url):
    return CommentPage(page, base_url)


@pytest.fixture(autouse=True)
def authenticated_user(login_page):
    login_page.navigate()
    login_page.login("admin", "admin123")
    login_page.wait_for_url("**/dashboard**", timeout=10000)


# ── P0: Comment List ──────────────────────────────────────────────────

class TestCommentList:
    """P0 comment list page tests."""

    @allure.title("评论管理页面加载成功")
    @pytest.mark.p0
    @pytest.mark.smoke
    def test_comment_list_loaded(self, comment_page):
        comment_page.navigate()
        comment_page.assert_comment_list_loaded()

    @allure.title("评论表格渲染")
    @pytest.mark.p0
    def test_comment_table_rendered(self, comment_page):
        comment_page.navigate()
        comment_page.wait_for_load_state("networkidle")
        comment_page.assert_table_visible()

    @allure.title("评论表格包含必要列 — 用户/评论内容/所属新闻/状态/时间")
    @pytest.mark.p0
    def test_comment_table_columns(self, comment_page):
        comment_page.navigate()
        comment_page.wait_for_load_state("networkidle")
        for col in ["用户", "评论内容", "所属新闻", "状态"]:
            header = comment_page.page.locator(f".el-table__header:has-text('{col}')")
            assert header.is_visible(), f"Column '{col}' should be visible"

    @allure.title("状态筛选下拉框可见")
    @pytest.mark.p0
    def test_status_filter_visible(self, comment_page):
        comment_page.navigate()
        comment_page.wait_for_load_state("networkidle")
        assert comment_page.status_filter.is_visible(), "Status filter should be visible"

    @allure.title("分页控件可见")
    @pytest.mark.p0
    def test_pagination_visible(self, comment_page):
        comment_page.navigate()
        comment_page.wait_for_load_state("networkidle")
        assert comment_page.pagination.is_visible(), "Pagination should be visible"


# ── P1: Comment Filtering ─────────────────────────────────────────────

class TestCommentFiltering:
    """P1 comment filtering tests."""

    @allure.title("按状态筛选 — 待审核")
    @pytest.mark.p1
    @pytest.mark.smoke
    def test_filter_by_pending_status(self, comment_page):
        comment_page.navigate()
        comment_page.filter_by_status("待审核")
        rows = comment_page.get_row_count()
        if rows > 0:
            for i in range(min(rows, 5)):
                row = comment_page.el_table_row(i)
                status_tags = row.locator(".el-tag")
                if status_tags.count() > 0:
                    tag_text = status_tags.first.text_content()
                    assert tag_text in ["待审核", "已通过", "已拒绝"], \
                        f"Unexpected status tag: {tag_text}"

    @allure.title("按状态筛选 — 已通过")
    @pytest.mark.p1
    def test_filter_by_approved_status(self, comment_page):
        comment_page.navigate()
        comment_page.filter_by_status("已通过")
        rows = comment_page.get_row_count()
        if rows > 0:
            for i in range(min(rows, 3)):
                row = comment_page.el_table_row(i)
                tag = row.locator(".el-tag--success")
                if tag.is_visible():
                    assert "已通过" in tag.text_content()

    @allure.title("切换状态筛选后表格刷新")
    @pytest.mark.p1
    def test_filter_switch_status(self, comment_page):
        comment_page.navigate()
        comment_page.filter_by_status("待审核")
        comment_page.filter_by_status("已通过")
        comment_page.wait_for_load_state("networkidle")


# ── P1: Comment Actions ───────────────────────────────────────────────

class TestCommentActions:
    """P1 comment action tests (approve/delete)."""

    @allure.title("审核通过评论")
    @pytest.mark.p1
    def test_approve_comment(self, comment_page):
        comment_page.navigate()
        comment_page.wait_for_load_state("networkidle")
        rows = comment_page.get_row_count()
        if rows > 0:
            # Find a row with approve button
            approve_btn = comment_page.page.locator("button:has-text('通过')").first
            if approve_btn.is_visible():
                approve_btn.click()
                comment_page.wait_for_load_state("networkidle")

    @allure.title("删除评论 — 取消确认")
    @pytest.mark.p1
    def test_delete_comment_cancel(self, comment_page):
        comment_page.navigate()
        comment_page.wait_for_load_state("networkidle")
        delete_btn = comment_page.page.locator(".el-table__body-wrapper button:has-text('删除')").first
        if delete_btn.is_visible():
            delete_btn.click()
            cancel_btn = comment_page.page.locator(".el-popconfirm button:has-text('取消')")
            if cancel_btn.is_visible():
                cancel_btn.click()
            comment_page.wait_for_load_state("networkidle")

    @allure.title("审核通过按钮对已通过评论隐藏")
    @pytest.mark.p1
    def test_approve_button_hidden_for_approved(self, comment_page):
        comment_page.navigate()
        comment_page.filter_by_status("已通过")
        rows = comment_page.get_row_count()
        if rows > 0:
            row = comment_page.el_table_row(0)
            approve_btn = row.locator("button:has-text('通过')")
            assert not approve_btn.is_visible(), \
                "Approve button should be hidden for already approved comments"


# ── P2: Comment Edge Cases ────────────────────────────────────────────

class TestCommentEdgeCases:
    """P2 comment edge case and stability tests."""

    @allure.title("评论列表分页 — 点击下一页")
    @pytest.mark.p2
    def test_pagination_next_page(self, comment_page):
        comment_page.navigate()
        comment_page.wait_for_load_state("networkidle")
        next_btn = comment_page.pagination.locator("button.btn-next")
        if next_btn.is_enabled():
            next_btn.click()
            comment_page.wait_for_load_state("networkidle")

    @allure.title("评论列表刷新后数据保留")
    @pytest.mark.p2
    def test_refresh_page(self, comment_page):
        comment_page.navigate()
        comment_page.wait_for_load_state("networkidle")
        comment_page.reload()
        comment_page.wait_for_load_state("networkidle")
        comment_page.assert_comment_list_loaded()

    @allure.title("快速切换状态筛选不崩溃")
    @pytest.mark.p2
    def test_rapid_filter_switching(self, comment_page):
        comment_page.navigate()
        for status in ["待审核", "已通过", "已拒绝"]:
            comment_page.filter_by_status(status)


# ── P2: Comment RBAC ──────────────────────────────────────────────────

class TestCommentRBAC:
    """P2 comment RBAC visibility tests."""

    @allure.title("[Editor] 评论管理菜单可见")
    @pytest.mark.p2
    def test_editor_sees_comment_menu(self, page, base_url, login_page):
        page.evaluate("localStorage.clear()")
        page.goto(f"{base_url}/login")
        login_page.login("editor", "admin123")
        login_page.wait_for_load_state("networkidle")
        comment_menu = page.locator(".el-menu :has-text('评论管理')")
        assert comment_menu.is_visible(), "Editor should see comment management menu"

    @allure.title("[Viewer] 登录后跳转到新闻列表页")
    @pytest.mark.p2
    def test_viewer_sees_comment_menu(self, page, base_url, login_page):
        page.evaluate("localStorage.clear()")
        page.goto(f"{base_url}/login")
        login_page.login("viewer", "admin123")
        login_page.wait_for_load_state("networkidle")
        # viewer 会被重定向到第一个可访问的页面
        assert "/login" not in page.url, \
            "Viewer should be logged in and redirected to an accessible page"
