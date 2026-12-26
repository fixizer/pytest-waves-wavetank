import os

import pytest


@pytest.hookimpl(trylast="LAST" in os.environ)
def pytest_collection_finish(session):
    """Gives the first test of the wave main the node id of the last one of setup, its neighbour."""
    node = next(item for item in session.items if item.name == "test_b1")
    if hasattr(node, "_id"):
        node._id = node._id.parse("test_m.py::test_a2")
    else:
        node._nodeid = "test_m.py::test_a2"
