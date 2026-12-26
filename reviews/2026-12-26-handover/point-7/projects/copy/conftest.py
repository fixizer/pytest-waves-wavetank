import copy

import pytest


def put(node, nodeid):
    if hasattr(node, "_id"):
        node._id = node._id.parse(nodeid)
    else:
        node._nodeid = nodeid


@pytest.hookimpl(tryfirst=True)
def pytest_runtest_teardown(item):
    """While test_a runs, a copy of test_b with a node id of its own is put in after it."""
    items = item.session.items
    if item.name == "test_a" and len(items) == 3:
        new = copy.copy(items[2])
        put(new, new.nodeid + "[again]")
        items.insert(1, new)
