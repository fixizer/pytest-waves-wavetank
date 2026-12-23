"""Gap classify-2-2: a partial selection of one module is an error also where the run checks another module after it."""
from __future__ import annotations

import pytest

BOTH = pytest.mark.parametrize("run", ["sequential", "parallel"], indirect=True)

ASKS = 'import pytest\n\npytestmark = pytest.mark.wave_group(by="module", no_partial_selection=True)\n'


@BOTH
@pytest.mark.parametrize(
    "selection",
    [("test_m.py::test_a", "test_n.py"), ("test_n.py", "test_m.py::test_a"), ("-k", "not (test_m and test_b)")],
    ids=["the partial one first", "the partial one last", "-k"],
)
def test_partial_selection_of_one_of_two_modules_that_are_checked(pytester, run, selection):
    pytester.makeini("[pytest]\nwaves = main\nwaves_default = main\n")
    pytester.makepyfile(
        test_m=ASKS + "\n\ndef test_a():\n    pass\n\n\ndef test_b():\n    pass\n",
        test_n=ASKS + "\n\ndef test_c():\n    pass\n",
    )

    # The group of test_n.py is selected whole, which does not hide the partial selection of that of test_m.py.
    result = run(*selection)
    assert result.ret == pytest.ExitCode.USAGE_ERROR, (result.ret, result.outcomes)
    assert result.errors == [
        "ERROR: group 'test_m.py' of wave 'main' allows no partial selection (no_partial_selection=True), "
        "but the run leaves out test_m.py::test_b: select the whole group, as with: pytest test_m.py"
    ]
    assert result.outcomes == {}
