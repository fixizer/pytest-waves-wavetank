"""Gap readme-10: with -q, the plan shows the tests of each group too.

README.md, Usage: "pytest --waves-plan  # print waves, groups and tests without running them", and concept section 8.1:
the plan shows "the tests of each group".  -q may stand in addopts, where the user of the plan does not see it.
For tests/test_plan.py, whose fixture project this one repeats.
"""
import pytest

pytestmark = pytest.mark.parametrize("run", ["sequential", "parallel"], indirect=True)


@pytest.fixture
def project(pytester):
    """Three waves.  Two modules have tests in the first two."""
    pytester.makeini(
        """
        [pytest]
        waves = install web cleanup
        waves_default = web
        waves_continue_on_failure = web
        """
    )
    pytester.makepyfile(
        test_a="""
            import pytest


            @pytest.mark.wave("install")
            def test_a1():
                pass


            def test_a2():
                pass
        """,
        test_b="""
            import pytest


            def test_b1():
                assert False


            @pytest.mark.wave("install")
            def test_b2():
                pass
        """,
    )


@pytest.mark.parametrize("quiet", ["-q", "-qq"])
def test_plan_is_whole_with_quiet(run, project, quiet):
    result = run("--waves-plan", quiet)

    assert result.ret == pytest.ExitCode.OK
    assert result.order == []
    assert result.plan == {
        "install": [("test_a.py", ["test_a.py::test_a1"]), ("test_b.py", ["test_b.py::test_b2"])],
        "web": [("test_a.py", ["test_a.py::test_a2"]), ("test_b.py", ["test_b.py::test_b1"])],
        "cleanup": [],
    }
