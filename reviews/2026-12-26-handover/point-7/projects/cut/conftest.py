import pytest

@pytest.hookimpl(trylast=True)
def pytest_collection_finish(session):
    for item in session.items:
        if item.name == "test_c":
            item._nodeid = item._id = item.nodeid + "[asyncio]"
