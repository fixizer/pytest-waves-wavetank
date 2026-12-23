"""Gap classify-1-8: a group by class is the class as pytest collects it, not the Python class behind it."""
from __future__ import annotations

import pytest

BOTH = pytest.mark.parametrize("run", ["sequential", "parallel"], indirect=True)

#: Two classes of the collection that share one Python class, or its qualified name, with the keys of their groups.
SHARED = {
    "a nested class that two classes inherit": (
        """
        class Base:
            class TestInner(Steps):
                pass


        class TestPg(Base):
            pass


        class TestSqlite(Base):
            pass
        """,
        ["test_m.py::TestPg::TestInner", "test_m.py::TestSqlite::TestInner"],
    ),
    "classes that one function makes": (
        """
        def make():
            class TestSteps(Steps):
                pass

            return TestSteps


        TestPg = make()
        TestSqlite = make()
        """,
        ["test_m.py::TestPg", "test_m.py::TestSqlite"],
    ),
}

STEPS = """
import pytest

pytestmark = pytest.mark.wave_group(by="class", stop_on_failure=True)


class Steps:
    def test_1(self, request):
        assert "TestPg" not in request.node.nodeid

    def test_2(self):
        pass


"""


@BOTH
@pytest.mark.parametrize("case", list(SHARED))
def test_group_by_class_is_the_class_as_it_is_collected(pytester, run, case):
    pytester.makeini("[pytest]\nwaves = main\nwaves_default = main\n")
    source, (pg, sqlite) = SHARED[case]
    pytester.makepyfile(test_m=STEPS + "\n".join(line[8:] for line in source.strip("\n").splitlines()))

    # Each class of the collection is a group of its own, with its node id as the key.
    assert run("--waves-plan").plan == {
        "main": [(f"{key} (stop on failure)", [f"{key}::test_1", f"{key}::test_2"]) for key in (pg, sqlite)]
    }
    # So the failure in the one stops only that one.
    result = run()
    assert result.outcomes == {
        f"{pg}::test_1": "failed",
        f"{pg}::test_2": "skipped",
        f"{sqlite}::test_1": "passed",
        f"{sqlite}::test_2": "passed",
    }
    assert {nodeid: waves["group"] for (nodeid, when), waves in result.attributes.items() if when == "setup"} == {
        f"{key}::{name}": {"kind": "class", "key": key} for key in (pg, sqlite) for name in ("test_1", "test_2")
    }
