import pytest
def pytest_collection_finish(session):
    session.items.reverse()   # inside the one group
