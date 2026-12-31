"""A plugin that gives pytest-xdist a scheduler of its own, or looks at the one that it gets, in the way that STANDIN names.

With "+before" or "+after" at the end of the name, the worker gw0 goes down while it collects: before the other one has sent its
test list, or after it.
"""
import os
import time

import pytest
from xdist.scheduler import LoadScheduling

WAY, _, CRASH = os.environ.get("STANDIN", "").partition("+")


class Mine(LoadScheduling):
    pass


class Around:
    """Hands everything on to the scheduler that it is put around."""

    def __init__(self, inner):
        self.__dict__["inner"] = inner

    def __getattr__(self, name):
        return getattr(self.inner, name)


class Partly(Around):
    """Hands the workers and their test lists on, and hands out the tests in a way of its own."""

    def schedule(self):
        nodes = self.inner.nodes
        for number, node in enumerate(nodes):
            node.send_runtest_some(list(range(number, 6, len(nodes))))
            node.shutdown()

    def mark_test_complete(self, node, item_index, duration=0):
        pass


def plain(give, **marks):
    class Standin:
        @pytest.hookimpl(**marks)
        def pytest_xdist_make_scheduler(self, config, log):
            return give(None, config, log)

    return Standin()


def wrapper(give, **marks):
    class Standin:
        @pytest.hookimpl(wrapper=True, **marks)
        def pytest_xdist_make_scheduler(self, config, log):
            given = yield
            return give(given, config, log)

    return Standin()


def mine(given, config, log):
    return Mine(config, log)


WAYS = {
    "plain": lambda: plain(mine),
    "tryfirst": lambda: plain(mine, tryfirst=True),
    "trylast": lambda: plain(mine, trylast=True),
    "nothing": lambda: plain(lambda given, config, log: None, tryfirst=True),
    "wrapper": lambda: wrapper(mine),
    "outer": lambda: wrapper(mine, tryfirst=True),
    "look": lambda: wrapper(lambda given, config, log: given),
    "around": lambda: wrapper(lambda given, config, log: Around(given)),
    "partly": lambda: wrapper(lambda given, config, log: Partly(given)),
}


@pytest.hookimpl(tryfirst=True)
def pytest_collection_modifyitems(config):
    worker = getattr(config, "workerinput", {}).get("workerid")
    if (CRASH, worker) in (("before", "gw1"), ("after", "gw0")):
        time.sleep(2)
    if CRASH and worker == "gw0":
        os._exit(1)


def add(config):
    if WAY:
        config.pluginmanager.register(WAYS[WAY.split("-")[0]]())


if WAY.endswith("-start"):

    def pytest_sessionstart(session):
        add(session.config)

elif WAY.endswith("-first"):

    @pytest.hookimpl(tryfirst=True)
    def pytest_configure(config):
        add(config)

else:

    def pytest_configure(config):
        add(config)
