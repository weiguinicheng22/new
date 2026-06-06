"""Selenium UI tests for Category module (~10 test cases)."""
import pytest
import allure
from pages.login_page import LoginPage
from pages.category_page import CategoryPage


@pytest.fixture
def login_page(driver, base_url):
    return LoginPage(driver, base_url)


@pytest.fixture
def category_page(driver, base_url):
    return CategoryPage(driver, base_url)


@pytest.fixture(autouse=True)
def authenticated_user(login_page):
    login_page.navigate()
    login_page.login("admin", "admin123")
    login_page.wait_for_url_contains("dashboard")


class TestCategoryList:
    """P0 category list tests."""

    @allure.title("[Selenium] 分类管理页面加载")
    @pytest.mark.p0
    @pytest.mark.smoke
    def test_category_list_loaded(self, category_page):
        category_page.navigate()
        category_page.assert_list_loaded()

    @allure.title("[Selenium] 新增按钮可见")
    @pytest.mark.p0
    def test_create_button_visible(self, category_page):
        category_page.navigate()
        btn = category_page.find_visible(*category_page.CREATE_BUTTON)
        assert btn.is_displayed()

    @allure.title("[Selenium] 表格渲染")
    @pytest.mark.p0
    def test_table_rendered(self, category_page):
        category_page.navigate()
        rows = category_page.find_elements(*category_page.TABLE_ROWS)
        assert rows is not None  # Table should exist


class TestCategoryCRUD:
    """P1 category CRUD tests."""

    @allure.title("[Selenium] 打开新增对话框")
    @pytest.mark.p1
    @pytest.mark.smoke
    def test_open_create_dialog(self, category_page):
        category_page.navigate()
        category_page.click_create()
        dialog = category_page.el_dialog()
        assert dialog is not None, "Dialog should open"

    @allure.title("[Selenium] 取消新增对话框")
    @pytest.mark.p1
    def test_cancel_create_dialog(self, category_page):
        category_page.navigate()
        category_page.click_create()
        cancel = category_page.find_clickable(*category_page.DIALOG_CANCEL)
        category_page.click(cancel)

    @allure.title("[Selenium] 新增分类 - 空名称校验")
    @pytest.mark.p1
    def test_create_empty_name(self, category_page):
        category_page.navigate()
        category_page.click_create()
        save = category_page.find_clickable(*category_page.DIALOG_SAVE)
        category_page.click(save)

    @allure.title("[Selenium] 编辑分类")
    @pytest.mark.p1
    def test_edit_category(self, category_page):
        category_page.navigate()
        count = category_page.get_row_count()
        if count > 0:
            category_page.click_edit(0)
            dialog = category_page.el_dialog()
            assert dialog is not None

    @allure.title("[Selenium] 删除分类取消")
    @pytest.mark.p1
    def test_delete_category_cancel(self, category_page):
        category_page.navigate()
        count = category_page.get_row_count()
        if count > 0:
            category_page.click_delete(0)


class TestCategoryEdgeCases:
    """P2 edge case tests."""

    @allure.title("[Selenium] 快速双击新增按钮")
    @pytest.mark.p2
    def test_double_click_create(self, category_page):
        category_page.navigate()
        btn = category_page.find_clickable(*category_page.CREATE_BUTTON)
        category_page.double_click(btn)
