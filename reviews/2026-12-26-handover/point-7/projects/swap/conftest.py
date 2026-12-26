def pytest_collection_finish(session):
    """Runs the tests the other way round."""
    session.items.reverse()
