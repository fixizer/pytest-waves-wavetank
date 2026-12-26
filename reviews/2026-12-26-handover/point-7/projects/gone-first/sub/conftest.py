def pytest_collection_finish(session):
    """Takes the first test out of the run: a test may be gone.  In a worker, pytest-xdist sends the list only after this."""
    session.items[:] = [item for item in session.items if item.name != "test_a1"]
