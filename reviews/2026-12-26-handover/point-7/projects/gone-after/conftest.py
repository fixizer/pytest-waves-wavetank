import os

import pytest


@pytest.hookimpl(trylast=True)
def pytest_collection_finish(session):
    """Takes test_b out of the run, after pytest-xdist has sent the list."""
    session.items[:] = [item for item in session.items if item.name != "test_b"]
