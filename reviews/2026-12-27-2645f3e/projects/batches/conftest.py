"""Collects in two batches of two modules and runs the tests of each before the next, as the runner of buildkite-test-collector does.
BATCH=1 or 2: a hook reverses the tests of this one at the end of its collection."""
import os

import pytest


@pytest.hookimpl(tryfirst=True)
def pytest_collection(session):
    return True


def pytest_runtestloop(session):
    for paths in ["test_a.py", "test_b.py"], ["test_c.py", "test_d.py"]:
        session.perform_collect(paths)
        for item in session.items:
            item.config.hook.pytest_runtest_protocol(item=item, nextitem=None)
    return True


@pytest.hookimpl(trylast=True)
def pytest_collection_finish(session):
    session.batch = getattr(session, "batch", 0) + 1
    if str(session.batch) == os.environ.get("BATCH"):
        session.items.reverse()
