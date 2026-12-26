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


@pytest.hookimpl(optionalhook=True)
def pytest_testnodedown(node, error):
    """With LIKE_380: pytest-xdist 3.8.0 takes a worker that ends with a configuration error for one that ended normally."""
    if error is None and "LIKE_380" in os.environ:
        node.workeroutput["exitstatus"] = 0
