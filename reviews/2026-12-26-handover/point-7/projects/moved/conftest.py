import os
import pathlib
import time

import pytest

HOW = {
    "in-group": lambda items: items.sort(key=lambda item: (item.path.name, item.name)),
    "groups": lambda items: items.sort(key=lambda item: item.path.name, reverse=True),
    "all": lambda items: items.reverse(),
}[os.environ["HOW"]]


@pytest.hookimpl(trylast=os.environ.get("LAST") == "1")
def pytest_collection_finish(session):
    """Moves tests before a worker of pytest-xdist sends its list, or after it."""
    HOW(session.items)


@pytest.fixture(autouse=True)
def note(request):
    """Which process runs tests of which module."""
    pathlib.Path(f"ran-{request.path.stem}-{os.environ.get('PYTEST_XDIST_WORKER', 'one')}").touch()
    time.sleep(0.2)
