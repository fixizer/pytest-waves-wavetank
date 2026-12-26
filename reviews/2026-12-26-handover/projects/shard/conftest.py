import os

import pytest

KEPT = []


class Quick(pytest.Module):
    def collect(self):
        return [one for one in super().collect() if isinstance(one, pytest.Function)]


class Slow(pytest.Module):
    def collect(self):
        return [one for one in super().collect() if isinstance(one, pytest.Class)]


@pytest.hookimpl(tryfirst=True)
def pytest_collection_modifyitems(items):
    items.extend(KEPT)


def pytest_pycollect_makemodule(module_path, parent):
    KEPT.extend(parent.session.genitems(Slow.from_parent(parent, path=module_path)))
    return Quick.from_parent(parent, path=module_path)
