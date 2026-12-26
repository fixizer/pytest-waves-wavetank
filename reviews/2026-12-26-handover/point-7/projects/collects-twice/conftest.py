import pytest


@pytest.hookimpl(tryfirst=True)
def pytest_collection(session):
    """Collects twice, as a plugin can; pytest-xdist does it at each loop of --looponfail."""
    session.perform_collect()
    session.perform_collect()
    return True
