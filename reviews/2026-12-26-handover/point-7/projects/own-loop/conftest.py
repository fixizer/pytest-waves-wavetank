import os

import pytest


def pytest_collection_finish(session):
    """Runs the tests the other way round."""
    session.items.reverse()


@pytest.hookimpl(tryfirst=True)
def pytest_runtestloop(session):
    """A run loop of its own, as a plugin has that runs the tests in its own framework.

    With CATCH it keeps the error of a test for the end and goes on with the next one, as pytest-robotframework does.
    """
    errors = []
    for index, item in enumerate(session.items):
        following = session.items[index + 1] if index + 1 < len(session.items) else None
        try:
            item.config.hook.pytest_runtest_protocol(item=item, nextitem=following)
        except pytest.UsageError as error:
            if "CATCH" not in os.environ:
                raise
            errors.append(error)
    if errors:
        raise errors[0]
    return True
