import os

import pytest


def shown(node):
    """Adds the first line of the docstring to the node id."""
    if node.function.__doc__ and " - " not in node.nodeid:
        nodeid = f"{node.nodeid} - {node.function.__doc__}"
        if hasattr(node, "_id"):
            node._id = node._id.parse(nodeid)
        else:
            node._nodeid = nodeid


@pytest.hookimpl(wrapper=True, tryfirst=True)
def pytest_runtest_protocol(item):
    if os.environ["WHERE"] == "protocol":
        shown(item)
    return (yield)


@pytest.fixture(autouse=True)
def shown_name(request):
    if os.environ["WHERE"] == "fixture":
        shown(request.node)
