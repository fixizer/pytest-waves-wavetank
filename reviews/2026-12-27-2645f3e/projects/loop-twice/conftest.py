"""Runs the loop twice, and gives the first test another node id for good when it is torn down."""
import pytest


@pytest.hookimpl(tryfirst=True)
def pytest_runtestloop(session):
    if hasattr(session, "again"):
        return None
    session.again = True
    for _ in "ab":
        session.config.hook.pytest_runtestloop(session=session)
    return True


@pytest.hookimpl(trylast=True)
def pytest_runtest_teardown(item):
    if item.name == "test_a1" and "shown" not in item.nodeid:
        nodeid = item.nodeid + " - shown"
        if hasattr(item, "_id"):
            item._id = item._id.parse(nodeid)
        else:
            item._nodeid = nodeid
