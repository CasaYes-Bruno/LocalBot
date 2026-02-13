import os
import pathlib

TEST_DB_PATH = pathlib.Path("test.db")
os.environ.setdefault("DATABASE_URL", f"sqlite:///{TEST_DB_PATH}")
os.environ.setdefault("API_KEY", "test-token")


def pytest_sessionstart(session):  # noqa: D401
    if TEST_DB_PATH.exists():
        TEST_DB_PATH.unlink()


def pytest_sessionfinish(session, exitstatus):  # noqa: D401
    if TEST_DB_PATH.exists():
        TEST_DB_PATH.unlink()
