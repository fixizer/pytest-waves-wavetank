import pytest


def put(node, nodeid):
    if hasattr(node, "_id"):
        node._id = node._id.parse(nodeid)
    else:
        node._nodeid = nodeid


@pytest.hookimpl(wrapper=True)
def pytest_runtest_protocol(item):
    """Runs test_first once more inside test_a, by pytest's protocol, before test_a itself."""
    if item.name == "test_a":
        item.config.hook.pytest_runtest_protocol(item=item.session.items[0], nextitem=item)
    return (yield)


def pytest_runtest_setup(item):
    """Gives test_a another node id while it runs, for good."""
    if item.name == "test_a":
        put(item, item.nodeid + " - shown")
