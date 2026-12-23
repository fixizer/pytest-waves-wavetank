"""Gap test for classify-2-10: no_partial_selection takes True or False only, so None is an error too, wherever it is.

Would become the value "None" in the parametrizations of tests/test_whole.py:785, 797 and 835.
"""
from __future__ import annotations

import pytest

#: The pytestmark of the module and the decorator of its class: the keyword in the places shown, and with the
#: forms of the marker that do not take it.
PLACES = {
    "in the pytestmark": ('pytestmark = pytest.mark.wave_group(by="module", no_partial_selection=None)', ""),
    "on a class of the group of the module": ("", '@pytest.mark.wave_group(by="module", no_partial_selection=None)'),
    "on a class": ("", '@pytest.mark.wave_group(by="class", no_partial_selection=None)'),
    "with a name": ("", '@pytest.mark.wave_group("database", no_partial_selection=None)'),
    'with by="function"': ("", '@pytest.mark.wave_group(by="function", no_partial_selection=None)'),
}


@pytest.mark.parametrize("run", ["sequential", "parallel"], indirect=True)
@pytest.mark.parametrize("pytestmark, decorator", PLACES.values(), ids=list(PLACES))
def test_no_partial_selection_with_the_value_none(pytester, run, pytestmark, decorator):
    pytester.makeini("[pytest]\nwaves = main\nwaves_default = main\n")
    pytester.makepyfile(
        test_m="\n".join(
            ["import pytest", pytestmark, decorator, "class TestC:"]
            + ["    def test_1(self):", "        pass", "    def test_2(self):", "        pass"]
        )
    )

    # A part of the group.  Read as a keyword that is not given, None would let it run alone without a word.
    result = run("test_m.py::TestC::test_1")

    # Only True and False are accepted.
    assert result.ret == pytest.ExitCode.USAGE_ERROR
    assert result.order == []
    assert len(result.errors) == 1
    assert "test_m.py::TestC::test_1: " in result.errors[0] and "no_partial_selection=None)" in result.errors[0]
