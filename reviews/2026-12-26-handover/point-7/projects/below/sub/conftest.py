"""tryfirst hooks of a conftest file below the root directory: pytest registers it during the collection, so pluggy calls them before
those of every plugin that was registered earlier."""
import os

import pytest

WHAT = os.environ["WHAT"]


def put(node, nodeid):
    if hasattr(node, "_id"):
        node._id = node._id.parse(nodeid)
    else:
        node._nodeid = nodeid


def shown(item):
    """Shows the docstring of the test in its node id."""
    if item.function.__doc__:
        put(item, f"{item.nodeid} - {item.function.__doc__}")


@pytest.hookimpl(wrapper=True, tryfirst=True)
def pytest_runtest_protocol(item):
    """With "rename", each test gets its other node id before it starts; with "report", a leak is reported once the test is over."""
    if WHAT == "rename":
        shown(item)
    result = yield
    if WHAT == "report" and item.function.__doc__:
        report = pytest.TestReport(item.nodeid, item.location, {}, "failed", "the test leaks a connection", "teardown", [], 0.0, 0.0, 0.0)
        item.ihook.pytest_runtest_logreport(report=report)
    return result


def pytest_runtest_setup(item):
    if WHAT == "report":
        shown(item)


@pytest.hookimpl(wrapper=True, tryfirst=True)
def pytest_runtest_logreport(report):
    """Sees report.waves before all other hooks."""
    if not hasattr(report, "node"):
        with open("waves.log", "a") as f:
            f.write(f"{report.nodeid} {report.when} {report.outcome} {getattr(report, 'waves', 'no attribute')}\n")
    return (yield)
