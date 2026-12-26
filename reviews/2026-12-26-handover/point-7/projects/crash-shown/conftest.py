import os

import pytest


def put(node, nodeid):
    if hasattr(node, "_id"):
        node._id = node._id.parse(nodeid)
    else:
        node._nodeid = nodeid


@pytest.hookimpl(wrapper=True)
def pytest_runtest_protocol(item):
    """Gives a test another node id before it starts."""
    if item.name == "test_a":
        put(item, item.nodeid + " - shown")
    return (yield)


@pytest.fixture
def goes_down():
    """The worker crashes in the setup of the test."""
    if os.environ["WHERE"] == "setup":
        os._exit(7)
