"""A run loop that has the session collect the files in ORDER one after the other, runs each at once, and in the end runs each failed test once more."""
import os

import pytest


@pytest.hookimpl(tryfirst=True)
def pytest_collection(session):
    session.testscollected = 1
    return True


@pytest.hookimpl(tryfirst=True)
def pytest_runtestloop(session):
    failed = []
    for name in os.environ["ORDER"].split():
        for item in session.perform_collect([str(session.config.rootpath / name)]):
            before = session.testsfailed
            item.config.hook.pytest_runtest_protocol(item=item, nextitem=None)
            if session.testsfailed > before:
                failed.append(item)
    for item in failed:
        item.config.hook.pytest_runtest_protocol(item=item, nextitem=None)
    return True
