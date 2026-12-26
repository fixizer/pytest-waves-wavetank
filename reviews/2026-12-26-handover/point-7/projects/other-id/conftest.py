import os

import pytest


def put(node, nodeid):
    if hasattr(node, "_id"):
        node._id = node._id.parse(nodeid)
    else:
        node._nodeid = nodeid


@pytest.fixture(autouse=True)
def other(request):
    """Gives test_a the node id of a test of a later wave while it runs, or for good."""
    node = request.node
    own = node.nodeid
    if own == "test_m.py::test_a":
        put(node, f"test_m.py::{os.environ['TO']}")
    yield
    if own == "test_m.py::test_a" and "BACK" in os.environ:
        put(node, own)
