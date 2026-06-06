"""Database helper for direct DB access during tests (data setup/cleanup)."""
import pymysql
from contextlib import contextmanager
from typing import Optional, List, Dict, Any
from .logger import get_logger

logger = get_logger(__name__)


class DBHelper:
    """MySQL database helper for test data preparation and cleanup."""

    def __init__(self, config: dict):
        self.config = config

    @contextmanager
    def connection(self):
        """Context manager for a database connection."""
        conn = pymysql.connect(
            host=self.config["host"],
            port=self.config["port"],
            user=self.config["user"],
            password=self.config["password"],
            database=self.config["database"],
            charset=self.config.get("charset", "utf8mb4"),
            autocommit=True,
        )
        try:
            yield conn
        finally:
            conn.close()

    def execute(self, sql: str, params: tuple = None) -> int:
        """Execute a SQL statement and return affected rows."""
        with self.connection() as conn:
            with conn.cursor() as cursor:
                affected = cursor.execute(sql, params or ())
                logger.debug(f"SQL: {sql} | params={params} | affected={affected}")
                return affected

    def query_one(self, sql: str, params: tuple = None) -> Optional[Dict[str, Any]]:
        """Execute a query and return the first row as dict."""
        with self.connection() as conn:
            with conn.cursor(pymysql.cursors.DictCursor) as cursor:
                cursor.execute(sql, params or ())
                return cursor.fetchone()

    def query_all(self, sql: str, params: tuple = None) -> List[Dict[str, Any]]:
        """Execute a query and return all rows as list of dicts."""
        with self.connection() as conn:
            with conn.cursor(pymysql.cursors.DictCursor) as cursor:
                cursor.execute(sql, params or ())
                return cursor.fetchall()

    def cleanup_test_users(self, prefix: str = "test_user_"):
        """Remove test users created during testing."""
        affected = self.execute(
            "DELETE FROM tb_user WHERE username LIKE %s", (f"{prefix}%",)
        )
        logger.info(f"Cleaned up {affected} test users")

    def cleanup_test_news(self, prefix: str = "测试新闻"):
        """Remove test news created during testing."""
        affected = self.execute(
            "DELETE FROM tb_news WHERE title LIKE %s", (f"{prefix}%",)
        )
        logger.info(f"Cleaned up {affected} test news articles")
