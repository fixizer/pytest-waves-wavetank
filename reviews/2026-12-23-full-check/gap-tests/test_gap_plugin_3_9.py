"""What the plan says of the groups by class (concept section 8.1; open item 21, decisions 10 and 19)."""
from __future__ import annotations

import pytest

pytestmark = pytest.mark.parametrize("run", ["sequential", "parallel"], indirect=True)


def test_plan_shows_the_keywords_of_groups_by_class(pytester, run):
    pytester.makeini("[pytest]\nwaves = main\nwaves_default = main\n")
    pytester.makepyfile(
        test_m="""
            import pytest


            @pytest.mark.wave_group(by="class", no_partial_selection=True)
            class TestWhole:
                def test_1(self):
                    pass

                class TestNested:
                    def test_2(self):
                        pass


            @pytest.mark.wave_group(by="class", stop_on_failure=True)
            class TestStops:
                def test_3(self):
                    pass


            @pytest.mark.wave_group(by="class", stop_on_failure=True, no_partial_selection=True)
            class TestBoth:
                def test_4(self):
                    pass


            @pytest.mark.wave_group(by="class")
            class TestNeither:
                def test_5(self):
                    pass
        """
    )

    # A group by class says what it does as a group by module does, each class for itself.
    assert run("--waves-plan").plan == {
        "main": [
            ("test_m.py::TestWhole (no partial selection)", ["test_m.py::TestWhole::test_1"]),
            ("test_m.py::TestWhole::TestNested (no partial selection)", ["test_m.py::TestWhole::TestNested::test_2"]),
            ("test_m.py::TestStops (stop on failure)", ["test_m.py::TestStops::test_3"]),
            ("test_m.py::TestBoth (stop on failure, no partial selection)", ["test_m.py::TestBoth::test_4"]),
            ("test_m.py::TestNeither", ["test_m.py::TestNeither::test_5"]),
        ]
    }
