import pytest

@pytest.hookimpl(optionalhook=True)
def pytest_handlecrashitem(crashitem, report, sched):
    report.nodeid = report.nodeid + " (crashed)"
