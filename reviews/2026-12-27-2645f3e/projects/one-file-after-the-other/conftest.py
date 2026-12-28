import pytest


def pytest_collection():
    return True


def pytest_runtestloop(session):
    for name in "test_a.py", "test_b.py", "test_c.py":
        for item in session.perform_collect([name]):
            item.config.hook.pytest_runtest_protocol(item=item, nextitem=None)
    return True
