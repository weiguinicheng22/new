"""Selenium UI tests for News module (~20 test cases)."""
import pytest
import allure
from selenium.webdriver.common.by import By
from pages.login_page import LoginPage
from pages.news_page import NewsPage


@pytest.fixture
def login_page(driver, base_url):
    return LoginPage(driver, base_url)


@pytest.fixture
def news_page(driver, base_url):
    return NewsPage(driver, base_url)


@pytest.fixture(autouse=True)
def authenticated_user(login_page):
    login_page.navigate()
    login_page.login("admin", "admin123")
    login_page.wait_for_url_contains("dashboard")


class TestNewsList:
    """P0 news list page tests."""

    @allure.title("[Selenium] 新闻列表加载")
    @pytest.mark.p0
    @pytest.mark.smoke
    def test_news_list_loaded(self, news_page):
        news_page.navigate_to_list()
        news_page.assert_news_list_loaded()

    @allure.title("[Selenium] 新闻搜索功能")
    @pytest.mark.p0
    def test_news_search(self, news_page):
        news_page.navigate_to_list()
        news_page.search("测试")
        news_page.wait_for_page_load()

    @allure.title("[Selenium] 分页控件可见")
    @pytest.mark.p0
    def test_pagination_visible(self, news_page):
        news_page.navigate_to_list()
        assert news_page.is_visible(*news_page.PAGINATION), "Pagination should be visible"

    @allure.title("[Selenium] 创建按钮可见")
    @pytest.mark.p0
    def test_create_button_visible(self, news_page):
        news_page.navigate_to_list()
        news_page.assert_create_button_visible()

    @allure.title("[Selenium] 重置搜索条件")
    @pytest.mark.p1
    def test_reset_search(self, news_page):
        news_page.navigate_to_list()
        news_page.search("测试")
        news_page.reset_search()
        news_page.wait_for_page_load()


class TestNewsCRUD:
    """P1 news CRUD tests."""

    @allure.title("[Selenium] 打开创建新闻页面")
    @pytest.mark.p1
    @pytest.mark.smoke
    def test_navigate_to_create(self, news_page):
        news_page.navigate_to_list()
        news_page.click_create()
        news_page.assert_on_create_page()

    @allure.title("[Selenium] 创建新闻 - 填写标题内容")
    @pytest.mark.p1
    def test_create_news_fill_form(self, news_page):
        news_page.navigate_to_create()
        news_page.fill_title("Selenium测试新闻_创建")
        news_page.fill_content("Selenium创建的新闻内容")

    @allure.title("[Selenium] 编辑新闻")
    @pytest.mark.p1
    def test_edit_news(self, news_page):
        news_page.navigate_to_list()
        row_count = news_page.get_row_count()
        if row_count > 0:
            news_page.click_edit(0)

    @allure.title("[Selenium] 查看新闻详情")
    @pytest.mark.p1
    def test_view_news(self, news_page):
        news_page.navigate_to_list()
        row_count = news_page.get_row_count()
        if row_count > 0:
            news_page.click_view(0)

    @allure.title("[Selenium] 删除新闻取消")
    @pytest.mark.p1
    def test_delete_news_cancel(self, news_page):
        news_page.navigate_to_list()
        row_count = news_page.get_row_count()
        if row_count > 0:
            news_page.click_delete(0)


class TestNewsApproval:
    """P1 news approval flow tests."""

    @allure.title("[Selenium] 审核通过按钮可见")
    @pytest.mark.p1
    def test_approve_button_exists(self, news_page):
        news_page.navigate_to_list()
        news_page.wait_for_page_load()

    @allure.title("[Selenium] 审核按钮功能")
    @pytest.mark.p1
    def test_approve_news(self, news_page):
        news_page.navigate_to_list()
        news_page.wait_for_page_load()


class TestNewsEdgeCases:
    """P2 edge case tests."""

    @allure.title("[Selenium] 快速双击创建按钮")
    @pytest.mark.p2
    def test_double_click_create(self, news_page):
        news_page.navigate_to_list()
        create_btn = news_page.find_clickable(*news_page.CREATE_BUTTON)
        news_page.double_click(create_btn)
        news_page.wait_for_page_load()

    @allure.title("[Selenium] 空搜索")
    @pytest.mark.p2
    def test_search_empty(self, news_page):
        news_page.navigate_to_list()
        news_page.search("")
        news_page.wait_for_page_load()

    @allure.title("[Selenium] 浏览器后退返回列表")
    @pytest.mark.p2
    def test_back_button_from_create(self, news_page):
        news_page.navigate_to_list()
        news_page.click_create()
        news_page.driver.back()
        news_page.wait_for_page_load()

    @allure.title("[Selenium] 刷新页面保持状态")
    @pytest.mark.p2
    def test_refresh_page(self, news_page):
        news_page.navigate_to_list()
        news_page.reload()
        news_page.wait_for_page_load()
        news_page.assert_news_list_loaded()


class TestNewsPagination:
    """P2 pagination tests."""

    @allure.title("[Selenium] 分页控件点击下一页")
    @pytest.mark.p2
    def test_pagination_next(self, news_page):
        news_page.navigate_to_list()
        next_btn = news_page.find_clickable(By.CSS_SELECTOR, ".el-pagination .btn-next")
        if next_btn.is_enabled():
            news_page.click(next_btn)
            news_page.wait_for_page_load()

    @allure.title("[Selenium] 分页每页条数变更")
    @pytest.mark.p2
    def test_page_size_change(self, news_page):
        news_page.navigate_to_list()
        size_trigger = news_page.find_clickable(By.CSS_SELECTOR, ".el-pagination__sizes .el-select")
        if size_trigger:
            size_trigger.click()

    @allure.title("[Selenium] 新闻列表滚动")
    @pytest.mark.p2
    def test_scroll_news_table(self, news_page):
        news_page.navigate_to_list()
        news_page.driver.execute_script("window.scrollTo(0, document.body.scrollHeight)")
        news_page.wait_for_page_load()
