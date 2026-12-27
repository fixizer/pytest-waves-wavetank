import os

import pytest
from _pytest.runner import collect_one_node

WHERE, ORDER = (os.environ.get(k, d) for k, d in (("WHERE", "session"), ("ORDER", "")))


class Counter(pytest.Collector):
    """Lists the classes of a module, to count their tests before pytest collects the module; no report lists the counter."""

    def collect(self):
        return self.classes


@pytest.hookimpl(wrapper=True, trylast=ORDER == "last", tryfirst=ORDER == "first")
def pytest_make_collect_report(collector):
    if isinstance(collector, pytest.Module) and not hasattr(collector, "tests"):
        collector.tests = 0
        above = {"session": collector.session, "directory": collector.parent, "module": collector}[WHERE]
        counter = Counter.from_parent(above, name="counter")
        counter.classes = [one for one in collector.collect() if isinstance(one, pytest.Class)]
        collector.tests = sum(len(collect_one_node(one).result) for one in collect_one_node(counter).result)
    return (yield)
