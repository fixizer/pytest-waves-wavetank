import pytest

@pytest.hookimpl(trylast=True)
def pytest_collection_finish(session):
    """Another object in the place of each test, with its node id."""
    for index, item in enumerate(session.items):
        session.items[index] = pytest.Function.from_parent(item.parent, name=item.name, callobj=item.obj)
