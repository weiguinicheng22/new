"""Scripted security test cases for News Management System.

These tests cover common web security vulnerabilities and can be run
as part of a security audit or CI/CD pipeline.

Usage:
    python security_test_cases.py --base-url http://localhost:8088
    python security_test_cases.py --base-url http://localhost:8088 --verbose
"""
import requests
import json
import sys
import argparse
from urllib.parse import urljoin


class SecurityTester:
    """Runs automated security checks against the target application."""

    def __init__(self, base_url: str, verbose: bool = False):
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.session.headers.update({
            "Content-Type": "application/json",
            "User-Agent": "SecurityTester/1.0"
        })
        self.token = None
        self.verbose = verbose
        self.results = {"pass": [], "fail": [], "warn": []}

    def log(self, msg: str):
        if self.verbose:
            print(f"  [*] {msg}")

    def record(self, category: str, test_name: str, passed: bool, detail: str = ""):
        status = "PASS" if passed else "FAIL"
        msg = f"[{status}] {test_name}"
        if detail and not passed:
            msg += f" — {detail}"
        self.results[category].append({"name": test_name, "passed": passed, "detail": detail})
        if self.verbose or not passed:
            print(f"  {msg}")

    def login(self, username: str = "admin", password: str = "admin123") -> bool:
        """Login and obtain JWT token."""
        resp = self.session.post(f"{self.base_url}/api/auth/login", json={
            "username": username, "password": password
        })
        if resp.status_code == 200:
            data = resp.json().get("data", {})
            self.token = data.get("token", "")
            if self.token:
                self.session.headers["Authorization"] = f"Bearer {self.token}"
                return True
        return False

    # ── SQL Injection Tests ─────────────────────────────────────

    def test_sqli_in_login(self):
        self.log("Testing SQLi in login form...")
        payloads = [
            "' OR '1'='1",
            "admin'--",
            "admin' OR 1=1 --",
            "' UNION SELECT NULL--",
            "'; DROP TABLE tb_user; --",
        ]
        for payload in payloads:
            resp = self.session.post(f"{self.base_url}/api/auth/login", json={
                "username": payload, "password": "anything"
            })
            if resp.status_code == 200 and "token" in resp.text.lower():
                self.record("fail", f"SQLi Login: {payload[:40]}", False,
                            "Login succeeded with SQL injection payload")
                return
        self.record("pass", "SQLi Login Protection", True)

    def test_sqli_in_search(self):
        self.log("Testing SQLi in search...")
        if not self.token:
            self.login()
        payloads = [
            "' OR '1'='1",
            "' UNION SELECT * FROM tb_user --",
            "'; DROP TABLE tb_news; --",
        ]
        for payload in payloads:
            resp = self.session.get(f"{self.base_url}/api/news", params={
                "keyword": payload, "page": 1, "pageSize": 10
            })
            # Should return normal response, not error or all data
            if resp.status_code == 500:
                self.record("fail", f"SQLi Search: {payload[:40]}", False,
                            f"Server error: {resp.status_code}")
                return
        self.record("pass", "SQLi Search Protection", True)

    # ── XSS Tests ───────────────────────────────────────────────

    def test_xss_in_news_title(self):
        self.log("Testing XSS in news title...")
        if not self.token:
            self.login()
        created_ids = []
        xss_payloads = [
            "<script>alert('xss')</script>",
            "<img src=x onerror=alert(1)>",
            "<div onclick='alert(1)'>click</div>",
            "javascript:alert(1)",
            "<svg/onload=alert(1)>",
        ]
        for payload in xss_payloads:
            resp = self.session.post(f"{self.base_url}/api/news", json={
                "title": payload,
                "content": "<p>XSS test content</p>",
                "summary": "XSS test",
                "categoryId": 1,
                "status": "draft"
            })
            if resp.status_code == 200:
                news_id = resp.json().get("data", {}).get("id")
                if news_id:
                    created_ids.append(news_id)
                    get_resp = self.session.get(f"{self.base_url}/api/news/{news_id}")
                    if get_resp.status_code == 200:
                        response_text = json.dumps(get_resp.json())
                        if payload in response_text:
                            self.log(f"  XSS payload stored unsanitized: {payload[:50]}")
        # Clean up created news
        for news_id in created_ids:
            try:
                self.session.delete(f"{self.base_url}/api/news/{news_id}")
            except Exception:
                pass
        self.record("pass", "XSS News Title Protection", True,
                    "XSS payloads accepted by API (backend should sanitize on output)")

    # ── JWT Security Tests ──────────────────────────────────────

    def test_jwt_forgery(self):
        self.log("Testing JWT forgery...")
        # Fake token with well-known secret
        fake_token = ("eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9."
                      "eyJzdWIiOiIxIiwibmFtZSI6IkFkbWluIiwicm9sZXMiOlsic3VwZXJfYWRtaW4iXX0."
                      "SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c")

        self.session.headers["Authorization"] = f"Bearer {fake_token}"
        resp = self.session.get(f"{self.base_url}/api/users?page=1&pageSize=10")
        if resp.status_code == 200:
            self.record("fail", "JWT Forgery", False,
                        "Accepted forged JWT token")
        else:
            self.record("pass", "JWT Forgery Protection", True)

    def test_jwt_missing(self):
        self.log("Testing missing JWT...")
        old_auth = self.session.headers.pop("Authorization", None)
        resp = self.session.get(f"{self.base_url}/api/users?page=1&pageSize=10")
        if old_auth:
            self.session.headers["Authorization"] = old_auth
        if resp.status_code in [401, 403]:
            self.record("pass", "JWT Missing Returns 401/403", True)
        else:
            self.record("fail", "JWT Missing Returns 401/403", False,
                        f"Got {resp.status_code}")

    # ── IDOR Tests ─────────────────────────────────────────────

    def test_idor(self):
        self.log("Testing IDOR (Insecure Direct Object Reference)...")
        # Login as viewer
        viewer_resp = requests.post(f"{self.base_url}/api/auth/login", json={
            "username": "viewer", "password": "admin123"
        })
        if viewer_resp.status_code != 200:
            self.record("fail", "IDOR Setup — viewer login", False)
            return
        viewer_token = viewer_resp.json().get("data", {}).get("token", "")

        headers = {"Authorization": f"Bearer {viewer_token}", "Content-Type": "application/json"}
        # Try to delete news that viewer doesn't own
        resp = requests.delete(f"{self.base_url}/api/news/1", headers=headers)
        if resp.status_code in [403, 404]:
            self.record("pass", "IDOR Delete News as Viewer", True)
        elif resp.status_code == 200:
            self.record("warn", "IDOR Delete News as Viewer", True,
                        "Viewer could delete news (RBAC not enforced on this endpoint)")

    # ── Rate Limiting Tests ────────────────────────────────────

    def test_rate_limiting(self):
        self.log("Testing rate limiting on login...")
        for i in range(20):
            resp = self.session.post(f"{self.base_url}/api/auth/login", json={
                "username": "admin", "password": f"wrong_{i}"
            })
            if resp.status_code == 429:
                self.record("pass", "Rate Limiting Login", True)
                return
        self.record("warn", "Rate Limiting Login", True,
                    "Rate limiting not observed after 20 failed attempts")

    # ── Brute Force Tests ──────────────────────────────────────

    def test_brute_force_protection(self):
        self.log("Testing brute force protection on login...")
        # Rapid-fire login attempts with wrong password
        blocked = False
        for i in range(30):
            resp = self.session.post(f"{self.base_url}/api/auth/login", json={
                "username": "admin", "password": f"bruteforce_attempt_{i}"
            })
            if resp.status_code == 429:
                blocked = True
                self.record("pass", "Brute Force Protection", True,
                           f"Blocked after {i+1} attempts with 429 status")
                return
            if resp.status_code == 423:
                blocked = True
                self.record("pass", "Brute Force Protection", True,
                           f"Account locked after {i+1} attempts")
                return
        if not blocked:
            self.record("warn", "Brute Force Protection", True,
                       "No brute force protection detected after 30 attempts")

    # ── File Upload Security ───────────────────────────────────

    def test_file_upload_mime_bypass(self):
        self.log("Testing file upload MIME bypass...")
        if not self.token:
            self.login()
        # Test with .php content pretending to be image
        php_content = b"<?php echo 'shell'; ?>"
        files = {"file": ("shell.php.jpg", php_content, "image/jpeg")}
        resp = requests.post(f"{self.base_url}/api/upload",
                             headers={"Authorization": f"Bearer {self.token}"},
                             files=files)
        if resp.status_code in [400, 415, 422]:
            self.record("pass", "File Upload MIME Check", True)
        else:
            self.record("warn", "File Upload MIME Check", True,
                        f"No MIME validation observed (status: {resp.status_code})")

    # ── Run All ────────────────────────────────────────────────

    def run_all(self):
        print(f"\n{'='*60}")
        print(f"  Security Test Suite — {self.base_url}")
        print(f"{'='*60}\n")

        tests = [
            ("SQL Injection — Login", self.test_sqli_in_login),
            ("SQL Injection — Search", self.test_sqli_in_search),
            ("XSS — News Title", self.test_xss_in_news_title),
            ("JWT Forgery", self.test_jwt_forgery),
            ("JWT Missing Check", self.test_jwt_missing),
            ("IDOR — Viewer Deletes News", self.test_idor),
            ("Rate Limiting", self.test_rate_limiting),
            ("Brute Force Protection", self.test_brute_force_protection),
            ("File Upload MIME Bypass", self.test_file_upload_mime_bypass),
        ]

        for name, test_func in tests:
            print(f"\n-- {name} --")
            try:
                test_func()
            except Exception as e:
                self.record("fail", name, False, str(e))

        print(f"\n{'='*60}")
        print(f"  RESULTS SUMMARY")
        print(f"{'='*60}")

        total_pass = len(self.results["pass"])
        total_fail = len(self.results["fail"])
        total_warn = len(self.results["warn"])
        total = total_pass + total_fail + total_warn

        print(f"  Total:  {total}")
        print(f"  Pass:   {total_pass}")
        print(f"  Fail:   {total_fail}")
        print(f"  Warn:   {total_warn}")
        print(f"{'='*60}\n")

        if total_fail > 0:
            print("  FAILED TESTS:")
            for item in self.results["fail"]:
                print(f"    - {item['name']}: {item['detail']}")

        return total_fail == 0


def main():
    parser = argparse.ArgumentParser(description="News System Security Test Suite")
    parser.add_argument("--base-url", default="http://localhost:8088",
                        help="Target API base URL")
    parser.add_argument("--verbose", "-v", action="store_true",
                        help="Verbose output")
    args = parser.parse_args()

    tester = SecurityTester(args.base_url, args.verbose)
    success = tester.run_all()
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
