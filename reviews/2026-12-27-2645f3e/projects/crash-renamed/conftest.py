import pytest


@pytest.hookimpl(optionalhook=True, tryfirst=True)
def pytest_handlecrashitem(crashitem, report, sched):
    report.nodeid += ' (crashed)'
