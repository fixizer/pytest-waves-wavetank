import pytest

def pytest_collection_modifyitems(session, config, items):
    """The smoke test runs with every selection."""
    module = pytest.Module.from_parent(session, path=config.rootpath / "smoke" / "deployed.py")
    items.extend(session.genitems(module))
