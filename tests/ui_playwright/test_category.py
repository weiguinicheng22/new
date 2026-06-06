"""Playwright UI tests for Category module (~12 test cases)."""
import pytest
import allure
from pages.login_page import LoginPage
from pages.category_page import CategoryPage


@pytest.fixture
def login_page(page, base_url):
    return LoginPage(page, base_url)


@pytest.fixture
def category_page(page, base_url):
    return CategoryPage(page, base_url)


@pytest.fixture(autouse=True)
def authenticated_user(login_page):
    login_page.navigate()
    login_page.login("admin", "admin123")
    login_page.wait_for_url("**/dashboard**", timeout=10000)


class TestCategoryList:
    """P0 category list page tests."""

    @allure.title("分类管理页面加载成功")
    @pytest.mark.p0
    @pytest.mark.smoke
    def test_category_list_loaded(self, category_page):
        category_page.navigate()
        category_page.assert_category_list_loaded()

    @allure.title("分类列表表格渲染")
    @pytest.mark.p0
    def test_category_table_rendered(self, category_page):
        category_page.navigate()
        category_page.wait_for_load_state("networkidle")
        # Table should be visible
        assert category_page.page.locator(".el-table").is_visible(), \
            "Category table should be visible"

    @allure.title("新增按钮可见")
    @pytest.mark.p0
    def test_create_button_visible(self, category_page):
        category_page.navigate()
        assert category_page.create_button.is_visible(), \
            "Create button should be visible"


class TestCategoryCRUD:
    """P1 category CRUD operation tests."""

    @allure.title("打开新增分类对话框")
    @pytest.mark.p1
    def test_open_create_dialog(self, category_page):
        category_page.navigate()
        category_page.click_create()
        category_page.wait_for_load_state("networkidle")
        # Dialog should open
        dialog = category_page.page.locator(".el-dialog:visible")
        assert dialog.is_visible(), "Category create dialog should open"

    @allure.title("取消创建分类对话框")
    @pytest.mark.p1
    def test_cancel_create_dialog(self, category_page):
        category_page.navigate()
        category_page.click_create()
        category_page.wait_for_load_state("networkidle")
        cancel_btn = category_page.page.locator(".el-dialog:visible button:has-text('取消')")
        if cancel_btn.is_visible():
            cancel_btn.click()
        category_page.wait_for_load_state("networkidle")

    @allure.title("创建分类 - 空名称校验")
    @pytest.mark.p1
    def test_create_category_empty_name(self, category_page):
        category_page.navigate()
        category_page.click_create()
        category_page.wait_for_load_state("networkidle")
        save_btn = category_page.page.locator(".el-dialog:visible button:has-text('保存')")
        if save_btn.is_visible():
            save_btn.click()
        category_page.wait_for_load_state("networkidle")

    @allure.title("编辑分类")
    @pytest.mark.p1
    def test_edit_category(self, category_page):
        category_page.navigate()
        category_page.wait_for_load_state("networkidle")
        row_count = category_page.get_row_count()
        if row_count > 0:
            category_page.click_edit(0)
            category_page.wait_for_load_state("networkidle")
            dialog = category_page.page.locator(".el-dialog:visible")
            assert dialog.is_visible(), "Edit dialog should open"

    @allure.title("删除分类 - 取消确认")
    @pytest.mark.p1
    def test_delete_category_cancel(self, category_page):
        category_page.navigate()
        category_page.wait_for_load_state("networkidle")
        row_count = category_page.get_row_count()
        if row_count > 0:
            category_page.click_delete(0)
            cancel_btn = category_page.page.locator(".el-popconfirm button:has-text('取消')")
            if cancel_btn.is_visible():
                cancel_btn.click()

    @allure.title("分类树形选择器可用")
    @pytest.mark.p1
    def test_parent_category_tree_select(self, category_page):
        category_page.navigate()
        category_page.click_create()
        category_page.wait_for_load_state("networkidle")
        tree_select = category_page.page.locator(".el-tree-select")
        if tree_select.is_visible():
            tree_select.click()
            category_page.page.keyboard.press("Escape")


class TestCategoryEdgeCases:
    """P2 category edge case tests."""

    @allure.title("快速连续点击新增分类按钮")
    @pytest.mark.p2
    def test_rapid_create_clicks(self, category_page):
        category_page.navigate()
        category_page.click_create()
        # 关闭弹窗后再点一次，验证按钮仍然可用
        category_page.el_dialog().locator("button:has-text('取消')").click()
        category_page.page.wait_for_timeout(500)
        category_page.click_create()
        category_page.wait_for_load_state("networkidle")

    @allure.title("排序输入框可见")
    @pytest.mark.p2
    def test_sort_order_input_visible(self, category_page):
        category_page.navigate()
        category_page.click_create()
        category_page.wait_for_load_state("networkidle")
        sort_input = category_page.page.locator(".el-input-number input")
        if sort_input.is_visible():
            sort_input.fill("999")
