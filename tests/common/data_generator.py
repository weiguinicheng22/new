"""Test data generator using Faker (Chinese locale)."""
from faker import Faker
import random
import string

fake = Faker("zh_CN")


def random_string(length: int = 8) -> str:
    """Generate a random alphanumeric string."""
    return "".join(random.choices(string.ascii_lowercase + string.digits, k=length))


def random_username() -> str:
    """Generate a unique username for testing."""
    return f"test_user_{random_string(6)}"


def random_password(min_length: int = 8, max_length: int = 16) -> str:
    """Generate a random password."""
    length = random.randint(min_length, max_length)
    return "".join(random.choices(string.ascii_letters + string.digits + "!@#$%", k=length))


def random_title() -> str:
    """Generate a news title."""
    return f"测试新闻_{fake.sentence(nb_words=4)[:30]}"


def random_content() -> str:
    """Generate random news content."""
    return f"<p>{fake.paragraph(nb_sentences=5)}</p>"


def random_summary() -> str:
    """Generate a random summary."""
    return fake.sentence(nb_words=15)[:100]


def random_category_name() -> str:
    """Generate a random category name."""
    return f"分类_{random_string(4)}"


def random_role_name() -> str:
    """Generate a random role name."""
    return f"测试角色_{random_string(4)}"


def random_role_code() -> str:
    """Generate a random role code."""
    return f"test_role_{random_string(4)}"
