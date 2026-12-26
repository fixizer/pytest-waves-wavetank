import pytest


@pytest.hookimpl(tryfirst=True)
def pytest_runtest_teardown(item):
    """While the first test runs, another object with another node id takes the place of the last test."""
    session = item.session
    if item.name == "test_a":
        old = session.items[-1]
        new = pytest.Function.from_parent(old.parent, name="test_c[late]", callobj=old.obj)
        session.items[-1] = new
