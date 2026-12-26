import os

import pytest


@pytest.hookimpl(wrapper=True)
def pytest_runtest_makereport(item, call):
    """Changes the node id of the report and not that of the test, as recipes for pytest-html do for names that are not ASCII.

    With ANEW it makes the report anew for that, so that nothing tells it from the report of something that is no test.
    """
    report = yield
    nodeid = report.nodeid + " - shown"
    if "ANEW" in os.environ:
        return pytest.TestReport(nodeid, report.location, report.keywords, report.outcome, report.longrepr, report.when)
    report.nodeid = nodeid
    return report
