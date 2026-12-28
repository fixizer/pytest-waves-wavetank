import pytest


def pytest_runtest_call(item):
    if item.name == "test_b1":
        inner = next(one for one in item.session.items if one.name == "test_b2")
        item.config.hook.pytest_runtest_protocol(item=inner, nextitem=item)
