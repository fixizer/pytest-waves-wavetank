import pytest

def pytest_collection_finish(session):
    f = session.items[0]
    session.items.append(pytest.Function.from_parent(f.parent, name="test_new", callobj=lambda: None))
