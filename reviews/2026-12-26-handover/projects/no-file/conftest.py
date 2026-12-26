import pytest



class Passes(pytest.Item):
    def runtest(self):
        pass


class Suite(pytest.Class):
    @classmethod
    def from_parent(cls, parent, **arguments):
        suite = super().from_parent(parent, name="Suite", path=parent.path, **arguments)
        suite.add_marker(pytest.mark.wave_group(by="class", no_partial_selection=True))
        return suite

    def collect(self):
        return [Passes.from_parent(self, name=name) for name in ("test_1", "test_2")]


@pytest.hookimpl(wrapper=True)
def pytest_pycollect_makeitem(collector, name, obj):
    made = yield
    return made if name != "test_n" else [*made, *Suite.from_parent(collector.parent).collect()[:1]]
