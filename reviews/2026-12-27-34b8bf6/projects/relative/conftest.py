"""A pytest.File beside the module of the same file.  KIND=relative (as it is here) or str: its path.  ORDER=first or last: it, or the module, reports first."""
import os
from pathlib import Path

import pytest


class Line(pytest.Item):
    def runtest(self):
        pass


class Lint(pytest.File):
    def collect(self):
        yield Line.from_parent(self, name="lint")


@pytest.hookimpl(wrapper=True)
def pytest_collect_file(file_path, parent):
    made = yield
    if file_path.name != "test_doc.py":
        return made
    path = str(file_path) if os.environ.get("KIND") == "str" else Path(file_path.name)
    lint = Lint.from_parent(parent, name="test_doc.py", path=path, nodeid="test_doc.py")
    return [*made, lint] if os.environ.get("ORDER") == "last" else [lint, *made]
