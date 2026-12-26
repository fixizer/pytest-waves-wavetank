import pytest


def put(node, nodeid):
    if hasattr(node, "_id"):
        node._id = node._id.parse(nodeid)
    else:
        node._nodeid = nodeid


def pytest_runtestloop(session):
    """Goes over the tests twice and puts the number of the pass into the node id of each test right before it starts it, as
    pytest-loop 1.0.13 does with --seconds (with pytest 9.0)."""
    names = [item.nodeid for item in session.items]
    for number in (1, 2):
        for index, item in enumerate(session.items):
            put(item, f"{names[index]}[ {number} ]")
            following = session.items[index + 1] if index + 1 < len(session.items) else None
            item.config.hook.pytest_runtest_protocol(item=item, nextitem=following)
    return True
