import pytest
@pytest.hookimpl(tryfirst=True)
def pytest_runtest_setup(item):
    if item.name == "test_a":
        items = item.session.items
        new = pytest.Function.from_parent(item.parent, name="test_new", callobj=item.obj)
        items.insert(items.index(item) + 1, new)
