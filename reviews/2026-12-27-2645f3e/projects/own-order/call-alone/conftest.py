"""A run loop in the order of the waves that runs each test by a function of pytest's own and reports its call alone."""
from _pytest.runner import runtestprotocol


def pytest_runtestloop(session):
    for item in session.items:
        for report in runtestprotocol(item, nextitem=None, log=False):
            if report.when == "call":
                item.ihook.pytest_runtest_logreport(report=report)
    return True
