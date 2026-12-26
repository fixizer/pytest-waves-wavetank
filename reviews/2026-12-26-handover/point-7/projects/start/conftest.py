import os

import pytest


@pytest.hookimpl(tryfirst=True)
def pytest_runtest_teardown(item):
    """While the first test runs, another object with another node id takes the place of the last test."""
    session = item.session
    if item.name == "test_a":
        old = session.items[-1]
        new = pytest.Function.from_parent(old.parent, name="test_c[late]", callobj=old.obj)
        session.items[-1] = new


@pytest.hookimpl(optionalhook=True)
def pytest_testnodedown(node, error):
    """With LIKE_380: pytest-xdist 3.8.0 takes a worker that ends with a configuration error for one that ended normally."""
    if error is None and "LIKE_380" in os.environ:
        node.workeroutput["exitstatus"] = 0
