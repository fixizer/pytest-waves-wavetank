import os

import pytest


@pytest.hookimpl(trylast="LAST" in os.environ)
def pytest_collection_finish(session):
    """Puts each test, or the whole run, in twice."""
    if os.environ["HOW"] == "each":
        session.items[:] = [item for item in session.items for _ in range(2)]
    else:
        session.items *= 2


@pytest.fixture(autouse=True)
def note(request):
    with open(f"ran-{request.node.name}", "a") as file:
        print("ran", file=file)
