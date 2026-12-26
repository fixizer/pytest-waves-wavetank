import os

import pytest
from _pytest.runner import runtestprotocol

OWN = "test_m.py::test_a"


def put(node, nodeid):
    if hasattr(node, "_id"):
        node._id = node._id.parse(nodeid)
    else:
        node._nodeid = nodeid


def pytest_runtest_setup(item):
    """Gives test_a the node id of a test of a later wave while it runs, or for good."""
    if item.nodeid == OWN:
        put(item, f"test_m.py::{os.environ['TO']}")


@pytest.hookimpl(wrapper=True)
def pytest_runtest_teardown(item):
    """With BACK: gives it its own node id again, before pytest makes the report of its teardown."""
    result = yield
    if item.name == "test_a" and "BACK" in os.environ:
        put(item, OWN)
    return result


def pytest_runtest_protocol(item, nextitem):
    """With LATER: logs the reports of a test when it has ended, as a plugin does that can run it again."""
    if "LATER" in os.environ:
        item.ihook.pytest_runtest_logstart(nodeid=item.nodeid, location=item.location)
        for report in runtestprotocol(item, nextitem=nextitem, log=False):
            item.ihook.pytest_runtest_logreport(report=report)
        item.ihook.pytest_runtest_logfinish(nodeid=item.nodeid, location=item.location)
        return True


@pytest.hookimpl(trylast=True)
def pytest_runtest_logreport(report):
    if (report.when == "call" or report.skipped) and not hasattr(report, "node"):
        with open("waves.log", "a") as f:
            f.write(f"{report.nodeid} {report.when} {report.outcome} {getattr(report, 'waves', 'no attribute')}\n")
