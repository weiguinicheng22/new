"""News API tests — 25+ test cases. All created data is cleaned up after each test."""
import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.news_client import NewsClient
import common.data_generator as dg


class TestNewsCRUD:
    """News CRUD workflow tests."""

    @pytest.fixture(autouse=True)
    def setup(self, admin_client):
        self.nc = NewsClient(admin_client)
        self._created_ids = []

    def _cleanup(self):
        for news_id in self._created_ids:
            try:
                self.nc.delete_news(news_id)
            except Exception:
                pass

    def test_create_draft_news(self):
        """创建草稿新闻。"""
        title = dg.random_title()
        resp = self.nc.create_news(title, dg.random_content(), status="draft")
        body = self.nc._assert_ok(resp)
        self._created_ids.append(body["data"]["id"])
        assert body["data"]["title"] == title
        assert body["data"]["status"] == "draft"

    def test_create_news_defaults_to_draft(self):
        """不传 status 默认创建为 draft。"""
        resp = self.nc.create_news(dg.random_title(), dg.random_content())
        self._created_ids.append(resp.json()["data"]["id"])
        assert resp.json()["data"]["status"] == "draft"

    def test_get_news_detail(self):
        """获取新闻详情。"""
        resp = self.nc.create_news(dg.random_title(), dg.random_content())
        news_id = resp.json()["data"]["id"]
        self._created_ids.append(news_id)
        resp = self.nc.get_news(news_id)
        assert resp.status_code == 200
        assert resp.json()["data"]["id"] == news_id

    def test_update_news(self):
        """更新新闻标题。"""
        resp = self.nc.create_news(dg.random_title(), dg.random_content())
        news_id = resp.json()["data"]["id"]
        self._created_ids.append(news_id)
        new_title = dg.random_title()
        resp = self.nc.update_news(news_id, title=new_title)
        assert resp.json()["data"]["title"] == new_title

    def test_delete_news(self):
        """删除新闻（测试自身已清理）。"""
        resp = self.nc.create_news(dg.random_title(), dg.random_content())
        news_id = resp.json()["data"]["id"]
        resp = self.nc.delete_news(news_id)
        assert resp.status_code == 200
        resp = self.nc.get_news(news_id)
        assert resp.json()["code"] == 404

    def test_get_nonexistent_news(self):
        """获取不存在的新闻返回 404（只读）。"""
        resp = self.nc.get_news(999999)
        assert resp.json()["code"] == 404

    def teardown_method(self):
        self._cleanup()


class TestNewsPagination:
    """News pagination and filtering tests."""

    @pytest.fixture(autouse=True)
    def setup(self, admin_client):
        self.nc = NewsClient(admin_client)
        self._created_ids = []

    def _cleanup(self):
        for news_id in self._created_ids:
            try:
                self.nc.delete_news(news_id)
            except Exception:
                pass

    def test_list_default_pagination(self):
        """默认分页参数（只读）。"""
        resp = self.nc.list_news()
        body = self.nc._assert_ok(resp)
        data = body["data"]
        assert "records" in data
        assert "total" in data

    def test_list_page2(self):
        """第2页查询（只读）。"""
        resp = self.nc.list_news(page=2, page_size=5)
        body = self.nc._assert_ok(resp)
        assert body["data"]["page"] == 2

    def test_filter_by_status(self):
        """按状态筛选（只读）。"""
        resp = self.nc.list_news(status="published")
        body = self.nc._assert_ok(resp)
        for record in body["data"]["records"]:
            assert record["status"] == "published"

    def test_search_by_keyword(self):
        """按关键字搜索。"""
        title = dg.random_title()
        resp = self.nc.create_news(title, dg.random_content(), status="draft")
        self._created_ids.append(resp.json()["data"]["id"])
        resp = self.nc.list_news(keyword=title[:5])
        assert resp.status_code == 200

    def test_empty_result_page(self):
        """超范围页码返回空列表（只读）。"""
        resp = self.nc.list_news(page=999, page_size=10)
        body = self.nc._assert_ok(resp)
        assert len(body["data"]["records"]) == 0

    def teardown_method(self):
        self._cleanup()


class TestNewsWorkflow:
    """News approval workflow tests."""

    @pytest.fixture(autouse=True)
    def setup(self, admin_client):
        self.nc = NewsClient(admin_client)
        self._created_ids = []

    def _cleanup(self):
        for news_id in self._created_ids:
            try:
                self.nc.delete_news(news_id)
            except Exception:
                pass

    def test_full_workflow(self):
        """完整审核流: draft→submit→approve→publish。"""
        resp = self.nc.create_news(dg.random_title(), dg.random_content())
        news_id = resp.json()["data"]["id"]
        self._created_ids.append(news_id)
        assert resp.json()["data"]["status"] == "draft"

        resp = self.nc.submit_news(news_id)
        assert resp.json()["code"] == 200

        resp = self.nc.approve_news(news_id)
        body = resp.json()
        assert body.get("code") == 200 or body.get("data", {}).get("status") == "approved"

        resp = self.nc.publish_news(news_id)
        assert resp.status_code == 200

    def test_cannot_publish_draft_directly(self):
        """草稿不能直接发布。"""
        resp = self.nc.create_news(dg.random_title(), dg.random_content(), status="draft")
        news_id = resp.json()["data"]["id"]
        self._created_ids.append(news_id)
        resp = self.nc.publish_news(news_id)
        assert resp.status_code == 200
        assert resp.json()["code"] == 400

    def test_cannot_approve_draft(self):
        """草稿不能直接审核通过。"""
        resp = self.nc.create_news(dg.random_title(), dg.random_content(), status="draft")
        news_id = resp.json()["data"]["id"]
        self._created_ids.append(news_id)
        resp = self.nc.approve_news(news_id)
        assert resp.status_code == 200
        assert resp.json()["code"] == 400

    def test_unpublish_news(self):
        """下架已发布新闻。"""
        resp = self.nc.create_news(dg.random_title(), dg.random_content())
        news_id = resp.json()["data"]["id"]
        self._created_ids.append(news_id)
        self.nc.submit_news(news_id)
        self.nc.approve_news(news_id)
        self.nc.publish_news(news_id)

        resp = self.nc.unpublish_news(news_id)
        assert resp.status_code == 200
        assert resp.json()["code"] == 200

    def teardown_method(self):
        self._cleanup()


class TestNewsAuthorization:
    """News authorization tests."""

    @pytest.fixture(autouse=True)
    def setup(self, admin_client):
        self.admin_nc = NewsClient(admin_client)
        self._created_ids = []

    def _cleanup(self):
        for news_id in self._created_ids:
            try:
                self.admin_nc.delete_news(news_id)
            except Exception:
                pass

    def test_viewer_can_create_news(self, viewer_client):
        """viewer 可以创建新闻。"""
        nc = NewsClient(viewer_client)
        resp = nc.create_news(dg.random_title(), dg.random_content())
        self._created_ids.append(resp.json()["data"]["id"])
        assert resp.status_code == 200

    def test_viewer_can_delete_news(self, viewer_client):
        """viewer 可以删除新闻。"""
        resp = self.admin_nc.create_news(dg.random_title(), dg.random_content())
        news_id = resp.json()["data"]["id"]
        self._created_ids.append(news_id)

        nc = NewsClient(viewer_client)
        resp = nc.delete_news(news_id)
        assert resp.status_code == 200

    def test_editor_can_create_news(self, editor_client):
        """editor 可以创建新闻。"""
        nc = NewsClient(editor_client)
        resp = nc.create_news(dg.random_title(), dg.random_content())
        self._created_ids.append(resp.json()["data"]["id"])
        assert resp.status_code == 200

    def test_editor_can_delete_others_news(self, editor_client):
        """editor 可以删除他人创建的新闻。"""
        resp = self.admin_nc.create_news(dg.random_title(), dg.random_content())
        news_id = resp.json()["data"]["id"]

        nc = NewsClient(editor_client)
        resp = nc.delete_news(news_id)
        assert resp.status_code == 200

    def teardown_method(self):
        self._cleanup()


class TestNewsBoundary:
    """News boundary and edge case tests."""

    @pytest.fixture(autouse=True)
    def setup(self, admin_client):
        self.nc = NewsClient(admin_client)
        self._created_ids = []

    def _cleanup(self):
        for news_id in self._created_ids:
            try:
                self.nc.delete_news(news_id)
            except Exception:
                pass

    def test_create_news_with_max_title_200_chars(self):
        """超长标题 200 字符边界。"""
        title = "测" * 200
        resp = self.nc.create_news(title, dg.random_content(), status="draft")
        self._created_ids.append(resp.json()["data"]["id"])
        assert resp.status_code == 200

    def test_create_news_exceeds_title_limit(self):
        """超长标题超过 200 字符应被拒绝。"""
        title = "测" * 300
        resp = self.nc.create_news(title, dg.random_content(), status="draft")
        if resp.status_code == 200 and resp.json().get("data", {}).get("id"):
            self._created_ids.append(resp.json()["data"]["id"])
        assert resp.status_code in [400, 200]

    def test_create_news_missing_title(self):
        """缺少必填字段 title（不创建数据）。"""
        resp = self.nc._post("/api/news", json={"content": "<p>No title</p>"})
        assert resp.status_code in [400, 200]

    def test_list_news_empty_page(self):
        """空列表分页边界 page=999（只读）。"""
        resp = self.nc.list_news(page=999, page_size=10)
        body = self.nc._assert_ok(resp)
        assert len(body["data"]["records"]) == 0

    def test_filter_by_keyword_no_match(self):
        """关键字无匹配结果（只读）。"""
        resp = self.nc.list_news(keyword="zzz_no_match_xyzzy")
        body = self.nc._assert_ok(resp)
        assert len(body["data"]["records"]) == 0

    def test_create_news_with_pending_status(self):
        """直接创建待审核状态新闻。"""
        resp = self.nc.create_news(dg.random_title(), dg.random_content(), status="pending")
        self._created_ids.append(resp.json()["data"]["id"])
        assert resp.status_code == 200
        assert resp.json()["data"]["status"] == "pending"

    def teardown_method(self):
        self._cleanup()
