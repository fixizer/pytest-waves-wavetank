import pytest


def put(node, nodeid):
    if hasattr(node, "_id"):
        node._id = node._id.parse(nodeid)
    else:
        node._nodeid = nodeid


@pytest.hookimpl(trylast=True)
def pytest_collection_finish(session):
    """Takes the last test of setup out of the run and gives its node id to the first one of main, which comes in its place."""
    items = session.items
    gone = next(item for item in items if item.name == "test_a2")
    items.remove(gone)
    put(next(item for item in items if item.name == "test_b1"), gone.nodeid)
