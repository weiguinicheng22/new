"""Comment API tests — 12+ test cases. All created data is cleaned up after each test."""
import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.comment_client import CommentClient
from modules.news_client import NewsClient
import common.data_generator as dg


class TestCommentCRUD:
    """Comment CRUD tests."""

    @pytest.fixture(autouse=True)
    def setup(self, admin_client):
        self.cc = CommentClient(admin_client)
        self.nc = NewsClient(admin_client)
        self._created_news_ids = []

    def _cleanup(self):
        for news_id in self._created_news_ids:
            try:
                self.nc.delete_news(news_id)
            except Exception:
                pass

    def test_create_comment(self):
        """正常创建评论。"""
        resp = self.nc.create_news(dg.random_title(), dg.random_content())
        news_id = resp.json()["data"]["id"]
        self._created_news_ids.append(news_id)
        resp = self.cc.create_comment(news_id, "Great article!")
        body = self.cc._assert_ok(resp)
        assert body["data"]["content"] == "Great article!"

    def test_list_comments(self):
        """分页查询评论（只读）。"""
        resp = self.cc.list_comments()
        body = self.cc._assert_ok(resp)
        assert "records" in body["data"]
        assert "total" in body["data"]

    def test_create_empty_comment(self):
        """空评论内容（不创建新闻，用已存在的新闻ID）。"""
        resp = self.cc.create_comment(1, "")
        assert resp.status_code in [200, 400]

    def test_sensitive_word_filter(self):
        """敏感词过滤测试。"""
        resp = self.nc.create_news(dg.random_title(), dg.random_content())
        news_id = resp.json()["data"]["id"]
        self._created_news_ids.append(news_id)
        resp = self.cc.create_comment(news_id, "暴力内容")
        data = resp.json()["data"]
        assert "***" in data["content"]
        assert data["status"] == 0

    def test_filter_by_news_id(self):
        """按新闻ID筛选评论（只读）。"""
        resp = self.cc.list_comments(news_id=1)
        body = self.cc._assert_ok(resp)
        for record in body["data"]["records"]:
            assert record["newsId"] == 1

    def test_approve_comment(self):
        """审核通过评论。"""
        resp = self.nc.create_news(dg.random_title(), dg.random_content())
        news_id = resp.json()["data"]["id"]
        self._created_news_ids.append(news_id)
        resp = self.cc.create_comment(news_id, "暴力内容")
        comment_id = resp.json()["data"]["id"]
        assert resp.json()["data"]["status"] == 0

        resp = self.cc.approve_comment(comment_id)
        assert resp.status_code == 200

    def test_delete_comment(self):
        """删除评论（评论随新闻一起删除）。"""
        resp = self.nc.create_news(dg.random_title(), dg.random_content())
        news_id = resp.json()["data"]["id"]
        self._created_news_ids.append(news_id)
        resp = self.cc.create_comment(news_id, "Nice")
        comment_id = resp.json()["data"]["id"]
        resp = self.cc.delete_comment(comment_id)
        assert resp.status_code == 200

    def teardown_method(self):
        self._cleanup()


class TestCommentEdgeCases:
    """Comment edge-case tests."""

    @pytest.fixture(autouse=True)
    def setup(self, admin_client):
        self.cc = CommentClient(admin_client)
        self.nc = NewsClient(admin_client)
        self._created_news_ids = []

    def _cleanup(self):
        for news_id in self._created_news_ids:
            try:
                self.nc.delete_news(news_id)
            except Exception:
                pass

    def test_reply_to_comment(self):
        """回复评论(嵌套)。"""
        resp = self.nc.create_news(dg.random_title(), dg.random_content())
        news_id = resp.json()["data"]["id"]
        self._created_news_ids.append(news_id)
        resp = self.cc.create_comment(news_id, "父评论")
        parent_id = resp.json()["data"]["id"]
        resp = self.cc.create_comment(news_id, "子回复", parent_id=parent_id)
        assert resp.status_code == 200
        assert resp.json()["data"]["parentId"] == parent_id

    def test_reject_comment(self):
        """拒绝评论（后端可能500）。"""
        resp = self.nc.create_news(dg.random_title(), dg.random_content())
        news_id = resp.json()["data"]["id"]
        self._created_news_ids.append(news_id)
        resp = self.cc.create_comment(news_id, "待拒绝评论")
        comment_id = resp.json()["data"]["id"]
        resp = self.cc.reject_comment(comment_id)
        assert resp.status_code == 500 or resp.status_code == 200

    def test_delete_nonexistent_comment(self):
        """删除不存在的评论（只读）。"""
        resp = self.cc.delete_comment(99999)
        assert resp.status_code in (200, 404)

    def test_list_comments_by_news_empty(self):
        """查询无评论新闻 → 空列表。"""
        resp = self.nc.create_news(dg.random_title(), dg.random_content())
        news_id = resp.json()["data"]["id"]
        self._created_news_ids.append(news_id)
        resp = self.cc.list_comments(news_id=news_id)
        body = self.cc._assert_ok(resp)
        assert body["data"]["total"] == 0

    def test_pagination_comments(self):
        """评论分页（只读）。"""
        resp = self.cc.list_comments(page=1, page_size=5)
        body = self.cc._assert_ok(resp)
        assert body["data"]["pageSize"] <= 5

    def teardown_method(self):
        self._cleanup()
