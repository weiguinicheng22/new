"""Locust performance test for News Management System.

Run modes:
  Smoke:  locust -f locustfile.py --headless -u 10  -t 2m
  Load:   locust -f locustfile.py --headless -u 100 -t 10m
  Stress: locust -f locustfile.py --headless -u 500 -t 10m
"""
from locust import HttpUser, task, between, events
import os
import time


BASE_URL = os.environ.get("BASE_URL", "http://localhost:8088")


class NewsSystemUser(HttpUser):
    """Simulated user of the News Management System."""

    wait_time = between(1, 3)

    def on_start(self):
        """Login and obtain JWT token before running tasks."""
        self.username = f"perf_user_{time.time()}"
        resp = self.client.post("/api/auth/login", json={
            "username": "admin",
            "password": "admin123"
        }, name="/api/auth/login [on_start]")
        if resp.status_code == 200:
            body = resp.json()
            token = body.get("data", {}).get("token", "")
            if token:
                self.client.headers.update({"Authorization": f"Bearer {token}"})

    # ── Task Distribution (weights) ────────────────────────────────

    @task(5)
    def browse_dashboard(self):
        """Dashboard — highest frequency task."""
        self.client.get("/api/dashboard/stats", name="/api/dashboard/stats")
        self.client.get("/api/dashboard/chart", name="/api/dashboard/chart")
        self.client.get("/api/dashboard/latest-comments", name="/api/dashboard/latest-comments")

    @task(4)
    def list_news(self):
        """News listing with pagination."""
        self.client.get("/api/news?page=1&pageSize=10", name="/api/news?page=1")
        self.client.get("/api/news?page=2&pageSize=10", name="/api/news?page=2")

    @task(3)
    def list_categories(self):
        """Category listing."""
        self.client.get("/api/categories/all", name="/api/categories/all")
        self.client.get("/api/categories?page=1&pageSize=100", name="/api/categories?page=1")

    @task(2)
    def search_news(self):
        """Search news by keyword."""
        keywords = ["测试", "新闻", "公告", "通知"]
        for kw in keywords:
            self.client.get(f"/api/news?keyword={kw}&page=1&pageSize=10",
                            name="/api/news?keyword=*")

    @task(2)
    def list_users(self):
        """User management listing."""
        self.client.get("/api/users?page=1&pageSize=10", name="/api/users?page=1")

    @task(1)
    def view_news_detail(self):
        """View a single news article."""
        self.client.get("/api/news/1", name="/api/news/{id}")

    @task(1)
    def create_news(self):
        """Create a news article (write operation)."""
        self.client.post("/api/news", json={
            "title": f"性能测试新闻_{int(time.time())}",
            "content": "<p>Locust性能测试自动生成的新闻内容。</p>",
            "summary": "性能测试摘要",
            "categoryId": 1,
            "status": "draft"
        }, name="/api/news [POST]")

    @task(1)
    def refresh_token(self):
        """Token refresh."""
        self.client.post("/api/auth/refresh", name="/api/auth/refresh")


# ── Custom events for reporting ────────────────────────────────────

@events.test_start.add_listener
def on_test_start(environment, **kwargs):
    print(f"\n{'='*60}")
    print(f"Locust Performance Test — News Management System")
    print(f"Target: {BASE_URL}")
    print(f"{'='*60}\n")


@events.request.add_listener
def on_request(request_type, name, response_time, response_length,
               exception, context, **kwargs):
    """Log slow requests (> 1000ms) for analysis."""
    if response_time > 1000:
        print(f"[SLOW] {name}: {response_time:.0f}ms")
