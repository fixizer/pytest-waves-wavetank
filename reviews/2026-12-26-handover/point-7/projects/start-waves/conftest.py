import pytest


@pytest.hookimpl(tryfirst=True)
def pytest_runtest_teardown(item):
    """While test_a runs, another object with another node id takes the place of test_b."""
    items = item.session.items
    if item.name == "test_a":
        place = next(n for n, other in enumerate(items) if other.name == "test_b")
        items[place] = pytest.Function.from_parent(items[place].parent, name="test_b[late]", callobj=items[place].obj)
