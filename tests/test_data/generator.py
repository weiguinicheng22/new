"""Test data generation script for populating test database.

Usage:
    python generator.py --db-host localhost --db-user root --db-password 123456 --db-name news_system
"""
import pymysql
import argparse
import sys
import os
from faker import Faker
from datetime import datetime, timedelta

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from common.data_generator import (
    random_username, random_password, random_title,
    random_content, random_summary, random_string
)

fake = Faker("zh_CN")


def generate_test_data(conn, num_users=10, num_news=50, num_comments=100):
    """Generate realistic test data for all tables."""
    cursor = conn.cursor()

    # Categories
    categories = [
        ("科技", "科技新闻与资讯", 1),
        ("体育", "体育赛事报道", 2),
        ("娱乐", "娱乐八卦新闻", 3),
        ("财经", "财经金融资讯", 4),
        ("教育", "教育行业动态", 5),
    ]
    for name, desc, sort_order in categories:
        cursor.execute(
            "INSERT INTO tb_category (name, description, sort_order, status) "
            "VALUES (%s, %s, %s, 1) "
            "ON DUPLICATE KEY UPDATE description=VALUES(description)",
            (name, desc, sort_order)
        )

    # Users
    test_users = []
    for i in range(num_users):
        username = f"test_author_{i+1:03d}"
        cursor.execute(
            "INSERT IGNORE INTO tb_user (username, password, nickname, email, status) "
            "VALUES (%s, %s, %s, %s, 1)",
            (username, "test123", f"测试作者{i+1}", f"{username}@test.com")
        )
        cursor.execute("SELECT id FROM tb_user WHERE username = %s", (username,))
        row = cursor.fetchone()
        if row:
            test_users.append(row[0])

    # News
    statuses = ["draft", "pending", "approved", "published", "rejected"]
    for i in range(num_news):
        cursor.execute(
            "INSERT INTO tb_news (title, content, summary, category_id, author_id, status, view_count, is_top, publish_time) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)",
            (
                f"测试新闻_{i+1:03d}: {fake.sentence(nb_words=4)[:40]}",
                f"<p>{fake.paragraph(nb_sentences=8)}</p>",
                fake.sentence(nb_words=15)[:100],
                (i % 5) + 1,
                test_users[i % len(test_users)],
                statuses[i % len(statuses)],
                fake.random_int(0, 10000),
                1 if i < 3 else 0,
                datetime.now() - timedelta(days=fake.random_int(1, 60))
            )
        )

    # Comments
    cursor.execute("SELECT id FROM tb_news")
    news_ids = [row[0] for row in cursor.fetchall()]
    for i in range(num_comments):
        if news_ids:
            cursor.execute(
                "INSERT INTO tb_comment (news_id, user_id, content, status) "
                "VALUES (%s, %s, %s, 1)",
                (
                    fake.random_element(news_ids),
                    fake.random_element(test_users) if test_users else 1,
                    fake.sentence(nb_words=fake.random_int(3, 20))
                )
            )

    conn.commit()
    print(f"[OK] Generated: {num_users} users, {num_news} news, {num_comments} comments, {len(categories)} categories")


def main():
    parser = argparse.ArgumentParser(description="Generate test data for News System")
    parser.add_argument("--db-host", default="localhost")
    parser.add_argument("--db-port", type=int, default=3306)
    parser.add_argument("--db-user", default="root")
    parser.add_argument("--db-password", default="123456")
    parser.add_argument("--db-name", default="news_system")
    parser.add_argument("--users", type=int, default=10)
    parser.add_argument("--news", type=int, default=50)
    parser.add_argument("--comments", type=int, default=100)
    args = parser.parse_args()

    conn = pymysql.connect(
        host=args.db_host,
        port=args.db_port,
        user=args.db_user,
        password=args.db_password,
        database=args.db_name,
        charset="utf8mb4"
    )
    try:
        generate_test_data(conn, args.users, args.news, args.comments)
    finally:
        conn.close()


if __name__ == "__main__":
    main()
