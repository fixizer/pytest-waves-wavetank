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
