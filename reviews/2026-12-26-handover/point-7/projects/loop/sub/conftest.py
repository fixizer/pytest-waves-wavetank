import os

import pytest

WHAT = os.environ["WHAT"]


def put(node, nodeid):
    if hasattr(node, "_id"):
        node._id = node._id.parse(nodeid)
    else:
        node._nodeid = nodeid


def pytest_runtestloop(session):
    """Changes the tests when the run loop begins, as a plugin could that hooks into it."""
    items = session.items
    if WHAT == "move":
        items.reverse()
    elif WHAT == "in-group":
        items[0], items[1] = items[1], items[0]
    elif WHAT == "rename":
        put(items[-1], items[-1].nodeid + "[x]")
    elif WHAT == "rename-first":
        put(items[0], items[0].nodeid + "[x]")
    elif WHAT == "take":  # the node id of a test of the last wave, for one of the first
        put(items[0], items[-1].nodeid)
    elif WHAT == "anew":  # another object in the place of each test, which has no note yet
        items[:] = [pytest.Function.from_parent(item.parent, name=item.name, callobj=item.obj) for item in items]
    elif WHAT == "add":
        items.append(pytest.Function.from_parent(items[-1].parent, name="test_new", callobj=lambda: None))


def pytest_runtest_setup(item):
    """With anew: gives all tests other node ids when the first one runs."""
    if WHAT == "anew" and not item.nodeid.endswith(" - shown"):
        for one in item.session.items:
            put(one, one.nodeid + " - shown")
