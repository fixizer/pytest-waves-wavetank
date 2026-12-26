import os
import pathlib

import pytest

WHEN = os.environ["WHEN"]


def own(item):
    """Runs a test of its own by pytest's protocol, as a plugin could."""

    def body():
        pathlib.Path("ran-own").touch()
        assert "FAIL" not in os.environ

    one = pytest.Function.from_parent(item.parent, name="test_own", callobj=body)
    item.config.hook.pytest_runtest_protocol(item=one, nextitem=item if WHEN != "after" else None)


@pytest.hookimpl(wrapper=True)
def pytest_runtest_protocol(item):
    if item.name == "test_a" and WHEN == "before":
        own(item)
    result = yield
    if item.name == "test_a" and WHEN == "after":
        own(item)
    return result


@pytest.hookimpl(optionalhook=True)
def pytest_testnodedown(node, error):
    """With LIKE_380: pytest-xdist 3.8.0 takes a worker that ends with a configuration error for one that ended normally."""
    if error is None and "LIKE_380" in os.environ:
        node.workeroutput["exitstatus"] = 0
