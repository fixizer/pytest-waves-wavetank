import os


def pytest_sessionfinish(session):
    if os.environ.get("PYTEST_XDIST_WORKER"):
        raise RuntimeError("a session-finish hook of a worker raises")
