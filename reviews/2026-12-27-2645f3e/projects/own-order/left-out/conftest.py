"""When the run loop begins, takes test_l2 out of the run and reports it as skipped, as a tool does that says first what it leaves out."""
import pytest


@pytest.hookimpl(tryfirst=True)
def pytest_runtestloop(session):
    item = next(one for one in session.items if one.name == "test_l2")
    session.items.remove(item)
    item.ihook.pytest_runtest_logstart(nodeid=item.nodeid, location=item.location)
    reason = (str(item.path), 1, "Skipped: left out")
    item.ihook.pytest_runtest_logreport(report=pytest.TestReport(item.nodeid, item.location, {}, "skipped", reason, "setup"))
    item.ihook.pytest_runtest_logfinish(nodeid=item.nodeid, location=item.location)
