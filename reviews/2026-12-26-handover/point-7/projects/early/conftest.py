import os
import pytest

WHAT = os.environ.get("WHAT", "rename")

@pytest.hookimpl(trylast=True)
def pytest_collection_modifyitems(session, items):
    if WHAT == "rename":
        items[-1]._nodeid = items[-1]._id = items[-1].nodeid + "[x]"
    elif WHAT == "add":
        items.append(pytest.Function.from_parent(items[-1].parent, name="test_new", callobj=lambda: None))
    elif WHAT == "move":
        items.reverse()
