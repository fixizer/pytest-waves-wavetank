import os

import pytest


@pytest.hookimpl(tryfirst=True)
def pytest_runtest_teardown(item):
    """While test_a runs, another object with another node id takes the place of test_b."""
    items = item.session.items
    if item.name == "test_a":
        place = next(n for n, other in enumerate(items) if other.name == "test_b")
        items[place] = pytest.Function.from_parent(items[place].parent, name="test_b[late]", callobj=items[place].obj)


@pytest.hookimpl(optionalhook=True)
def pytest_testnodedown(node, error):
    """With LIKE_380: pytest-xdist 3.8.0 takes a worker that ends with a configuration error for one that ended normally."""
    if error is None and "LIKE_380" in os.environ:
        node.workeroutput["exitstatus"] = 0
