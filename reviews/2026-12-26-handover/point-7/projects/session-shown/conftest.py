import os

import pytest

DONE = []


def put(node, nodeid):
    if hasattr(node, "_id"):
        node._id = node._id.parse(nodeid)
    else:
        node._nodeid = nodeid


@pytest.hookimpl(trylast=True)
def pytest_collection_finish(session):
    """With ANEW: another object in the place of each test, with its node id."""
    if "ANEW" in os.environ:
        for index, item in enumerate(session.items):
            session.items[index] = pytest.Function.from_parent(item.parent, name=item.name, callobj=item.obj)


def pytest_runtest_setup(item):
    """Gives all tests of the run other node ids when the first of them runs."""
    if not DONE:
        DONE.append(1)
        for one in item.session.items:
            put(one, one.nodeid + " - shown")
