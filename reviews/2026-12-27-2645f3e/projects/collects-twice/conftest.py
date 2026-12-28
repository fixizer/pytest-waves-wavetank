"""The session collects its tests twice, as a plugin's own pytest_collection can make it."""
import pytest


@pytest.hookimpl(tryfirst=True)
def pytest_collection(session):
    if session.config.pluginmanager.hasplugin("dsession"):
        return None
    session.perform_collect()
    session.perform_collect()
    return True
