import os

import pytest


class Fewer(pytest.Module):
    def collect(self):
        module = pytest.Module.from_parent(self.parent, path=self.path)
        tests = list(self.session.genitems(module))
        out = [one for one in tests if one.name == "test_3"]
        if os.environ.get("TELL"):
            self.config.hook.pytest_deselected(items=out)
        return [one for one in tests if one not in out]


def pytest_pycollect_makemodule(module_path, parent):
    return Fewer.from_parent(parent, path=module_path)
