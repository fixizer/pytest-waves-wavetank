"""Gap classify-2-4: no_partial_selection in a module of a package."""
from __future__ import annotations

import pytest

BOTH = pytest.mark.parametrize("run", ["sequential", "parallel"], indirect=True)

MARKER = "pytest.mark.wave_group(by={by!r}, no_partial_selection=True)"

#: The allowed places of the keyword for a group keyed by the module, each with a group of two tests.
PLACES = {
    "in the pytestmark": f"pytestmark = {MARKER.format(by='module')}\n\n\ndef test_a():\n    pass\n\n\ndef test_b():\n    pass\n",
    "in the pytestmark, by class": (
        f"pytestmark = {MARKER.format(by='class')}\n\n\ndef test_a():\n    pass\n\n\ndef test_b():\n    pass\n"
    ),
    "on test functions": "".join(f"@{MARKER.format(by='module')}\ndef {name}():\n    pass\n\n\n" for name in ("test_a", "test_b")),
    "on a class": f"@{MARKER.format(by='module')}\nclass TestC:\n    def test_a(self):\n        pass\n\n    def test_b(self):\n        pass\n",
}


@BOTH
@pytest.mark.parametrize("place", list(PLACES))
def test_keyword_in_a_module_of_a_package(pytester, run, place):
    pytester.makeini("[pytest]\nwaves = main\nwaves_default = main\n")
    package = pytester.mkpydir("pkg")
    (package / "test_m.py").write_text(f"import pytest\n\n\n{PLACES[place]}")

    # The package above the module is a directory, not a module: the places are those of a module with no package.
    result = run()
    assert (result.ret, result.errors) == (pytest.ExitCode.OK, [])
    assert list(result.outcomes.values()) == ["passed", "passed"]
    # And the group is selected only whole.
    first, second = result.order
    result = run(first)
    assert result.ret == pytest.ExitCode.USAGE_ERROR, (result.ret, result.outcomes)
    assert result.errors == [
        "ERROR: group 'pkg/test_m.py' of wave 'main' allows no partial selection (no_partial_selection=True), "
        f"but the run leaves out {second}: select the whole group, as with: pytest pkg/test_m.py"
    ]
