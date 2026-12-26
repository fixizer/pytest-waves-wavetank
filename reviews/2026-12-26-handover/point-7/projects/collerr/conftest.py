import pytest

def pytest_collection_finish(session):
    """Puts another test in the place of the last one, as anyio does with a marker that a hook adds."""
    last = session.items[-1]
    session.items[-1] = pytest.Function.from_parent(last.parent, name=last.name + "[asyncio]", callobj=last.obj)
