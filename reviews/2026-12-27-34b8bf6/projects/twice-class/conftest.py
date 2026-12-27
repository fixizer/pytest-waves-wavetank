import os
import pytest


def pytest_collection_modifyitems(session, items):
    """Runs test_buy once more at the end."""
    module = pytest.Module.from_parent(session, path=session.config.rootpath / "test_shop.py")
    found = session.genitems(module) if os.environ.get("HOW", "genitems") == "genitems" else module.collect()
    items.extend([one for one in found if one.name == "test_buy"])


class Shop(pytest.Module):
    pass


def pytest_pycollect_makemodule(module_path, parent):
    return Shop.from_parent(parent, path=module_path)
