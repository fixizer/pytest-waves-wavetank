import os

import pytest


class Quick(pytest.Module):
    pass


def pytest_pycollect_makemodule(module_path, parent):
    return Quick.from_parent(parent, path=module_path)


def pytest_collection_modifyitems(session, items):
    module = pytest.Module.from_parent(session, path=session.config.rootpath / "test_m.py")
    tests = session.genitems(module) if os.environ["HOW"] == "genitems" else module.collect()
    items.extend(test for test in tests if test.name == "test_1")
