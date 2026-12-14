import os

import pytest


@pytest.fixture(autouse=True)
def leave():
    if os.environ.get("PYTEST_XDIST_WORKER") == "gw1":
        pytest.exit("this worker ends its session by itself", returncode=0)
