import pytest


def pytest_collection_finish(session):
    """Runs the tests the other way round."""
    session.items.reverse()


@pytest.hookimpl(tryfirst=True)
def pytest_runtestloop(session):
    """A run loop of its own, as a plugin has that runs the tests in its own framework."""
    for index, item in enumerate(session.items):
        following = session.items[index + 1] if index + 1 < len(session.items) else None
        item.config.hook.pytest_runtest_protocol(item=item, nextitem=following)
    return True
