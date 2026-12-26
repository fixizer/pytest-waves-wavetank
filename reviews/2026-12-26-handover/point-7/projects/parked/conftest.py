import pytest


def put(node, nodeid):
    if hasattr(node, "_id"):
        node._id = node._id.parse(nodeid)
    else:
        node._nodeid = nodeid


@pytest.hookimpl(wrapper=True)
def pytest_runtest_protocol(item):
    """Gives a test another node id before it starts."""
    if item.name == "test_b":
        put(item, item.nodeid + " - shown")
    return (yield)
