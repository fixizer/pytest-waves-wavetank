import os
import pytest

HOOK = os.environ.get("HOOK", "setup")

def shown_name(node):
    """Shows the docstring of the test in its node id."""
    new = f"{node.nodeid} - {node.function.__doc__}"
    if hasattr(node, "_id"):
        node._id = node._id.parse(new)
    else:
        node._nodeid = new

if HOOK == "setup":
    @pytest.hookimpl(wrapper=True)
    def pytest_runtest_setup(item):
        shown_name(item)
        return (yield)
else:
    @pytest.hookimpl(wrapper=True)
    def pytest_runtest_protocol(item):
        shown_name(item)
        return (yield)
