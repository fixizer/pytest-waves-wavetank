import pytest


class Row(pytest.Item):
    def runtest(self):
        pass


class Rows(pytest.Directory):
    def collect(self):
        for name in ("row_1", "row_2"):
            yield Row.from_parent(self, name=name)


@pytest.hookimpl(wrapper=True)
def pytest_collect_file(file_path, parent):
    made = yield
    if file_path.name == "test_top.py":
        return [*made, Rows.from_parent(made[0], path=file_path.parent / "extra")]
    return made
