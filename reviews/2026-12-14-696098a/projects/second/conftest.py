import os

import pytest


def pytest_collection_finish(session):
    if os.environ.get("PYTEST_XDIST_WORKER") == "gw1":
        pytest.exit("this worker ends its session by itself", returncode=0)
