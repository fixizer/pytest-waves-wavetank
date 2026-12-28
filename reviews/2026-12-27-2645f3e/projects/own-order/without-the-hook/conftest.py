"""A run loop that runs the tests in the order of their files, by a function of pytest's own in place of pytest_runtest_protocol."""
from _pytest.runner import runtestprotocol


def pytest_runtestloop(session):
    for item in sorted(session.items, key=lambda one: one.path.name):
        runtestprotocol(item, nextitem=None)
    return True
