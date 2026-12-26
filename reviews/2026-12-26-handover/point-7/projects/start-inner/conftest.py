import pytest


@pytest.hookimpl(wrapper=True)
def pytest_runtest_protocol(item):
    """After test_a a plugin runs a test of its own, which nobody collected, by pytest's own protocol."""
    result = yield
    if item.name == "test_a":
        own = pytest.Function.from_parent(item.parent, name="test_own", callobj=lambda: None)
        item.config.hook.pytest_runtest_protocol(item=own, nextitem=None)
    return result
