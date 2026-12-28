"""Tests for a tree of menus: each menu has its own entry, and the menus below it.  The last one has itself below it."""
import pytest


class Entry(pytest.Item):
    def runtest(self):
        assert self.name


class Menu(pytest.Collector):
    def collect(self):
        yield Entry.from_parent(self, name=f"open {self.name}")
        yield Menu.from_parent(self, name=self.name)


def pytest_pycollect_makeitem(collector, name, obj):
    if name == "menu":
        return Menu.from_parent(collector, name=obj)
