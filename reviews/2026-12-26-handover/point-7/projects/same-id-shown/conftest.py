import os

import pytest

LATER = "LATER" in os.environ
DONE = []


def put(node, nodeid):
    if hasattr(node, "_id"):
        node._id = node._id.parse(nodeid)
    else:
        node._nodeid = nodeid


def anew(session, but=None):
    """Puts another object in the place of each test, with its node id."""
    for index, item in enumerate(session.items):
        if item is not but:
            session.items[index] = pytest.Function.from_parent(item.parent, name=item.name, callobj=item.obj)


@pytest.hookimpl(trylast=True)
def pytest_collection_finish(session):
    if not LATER:
        anew(session)


def pytest_runtest_setup(item):
    """Gives each test another node id while it runs, for good; with LATER, the first one puts the other objects in as well."""
    if LATER and not DONE:
        DONE.append(1)
        anew(item.session, but=item)
    put(item, item.nodeid + " - shown")
