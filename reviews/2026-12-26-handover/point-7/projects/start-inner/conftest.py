import os

import pytest


@pytest.hookimpl(wrapper=True)
def pytest_runtest_protocol(item):
    """After test_a a plugin runs a test of its own, which nobody collected, by pytest's own protocol."""
    result = yield
    if item.name == "test_a":
        own = pytest.Function.from_parent(item.parent, name="test_own", callobj=lambda: None)
        item.config.hook.pytest_runtest_protocol(item=own, nextitem=None)
    return result


@pytest.hookimpl(optionalhook=True)
def pytest_testnodedown(node, error):
    """With LIKE_380: pytest-xdist 3.8.0 takes a worker that ends with a configuration error for one that ended normally."""
    if error is None and "LIKE_380" in os.environ:
        node.workeroutput["exitstatus"] = 0
