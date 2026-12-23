"""The skips of a block in the summary of -rs (open item 6)."""
from __future__ import annotations

import pytest

pytestmark = pytest.mark.parametrize("run", ["sequential", "parallel"], indirect=True)


def test_tests_that_one_failed_wave_blocks_are_one_line_of_the_summary_for_each_wave(pytester, run):
    pytester.makeini("[pytest]\nwaves = a b c\n")
    pytester.makepyfile(
        test_a="""
            import pytest


            @pytest.mark.wave("a")
            def test_1():
                assert False
        """,
        test_b="""
            import pytest

            pytestmark = pytest.mark.wave("b")


            def test_2():
                pass


            @pytest.mark.parametrize("case", [1, 2])
            def test_3(case):
                pass


            class TestB:
                def test_4(self):
                    pass
        """,
        test_b_more="""
            import pytest


            @pytest.mark.wave("b")
            def test_5():
                pass


            @pytest.mark.wave("c")
            def test_6():
                pass


            @pytest.mark.wave("c")
            def test_7():
                pass
        """,
    )

    result = run("-rs")

    # pytest's -rs folds skips with the same location and reason into one line (open item 6).  The skips
    # of a block are made at one place in the plugin, not at the locations of the tests, and the reason
    # names the blocked wave and the failed one: one line for wave b, over its two modules, and one for c.
    assert sum(line.startswith("SKIPPED ") for line in result.stdout.lines) == 2, result.stdout.str()
    result.stdout.fnmatch_lines_random(
        [
            "SKIPPED [[]5[]] *: wave 'b' is blocked: wave 'a' failed",
            "SKIPPED [[]2[]] *: wave 'c' is blocked: wave 'a' failed",
        ]
    )
