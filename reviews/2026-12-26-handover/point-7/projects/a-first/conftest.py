import os
import pytest

WHAT = os.environ.get("WHAT", "rename")
FIRST = os.environ.get("FIRST", "1") == "1"

@pytest.hookimpl(tryfirst=FIRST)
def pytest_collection_finish(session):
    items = session.items
    if WHAT == "rename":
        items[-1]._nodeid = items[-1]._id = items[-1].nodeid + "[x]"
    elif WHAT == "add":
        items.append(pytest.Function.from_parent(items[-1].parent, name="test_new", callobj=lambda: None))
    elif WHAT == "replace":
        items[-1] = pytest.Function.from_parent(items[-1].parent, name="test_c[x]", callobj=items[-1].obj)
