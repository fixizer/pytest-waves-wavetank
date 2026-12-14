"""Make the scratch projects of this review under proj/."""
import sys, textwrap
from pathlib import Path

ROOT = Path(sys.argv[1])


def make(name, files):
    d = ROOT / name
    d.mkdir(parents=True, exist_ok=True)
    for f, text in files.items():
        (d / f).write_text(textwrap.dedent(text).lstrip("\n"), encoding="utf-8")


WAVE = """
    import pytest


    @pytest.mark.wave("{wave}")
    def test_{name}():
        pass
"""


def tests(*pairs, pre="", body="pass"):
    """A module with tests (name, wave)."""
    out = ["import pytest", "import time", "import os", pre, ""]
    for name, wave in pairs:
        out += ["", f'@pytest.mark.wave("{wave}")', f"def test_{name}():", f"    {body}", ""]
    return "\n".join(out)


UNDECLARED = tests(("a1", "instal"))
INI = "[pytest]\nwaves = install web\n"
INI2 = "[pytest]\nwaves = first second\n"

# 5a: a node id inside a module that fails to import
make("p5a", {"pytest.ini": INI, "test_a.py": UNDECLARED,
             "test_z.py": "import a_module_that_is_not_installed\n\n\ndef test_x():\n    pass\n"})
make("p5a_ok", {"pytest.ini": INI, "test_a.py": tests(("a1", "install")),
                "test_z.py": "import a_module_that_is_not_installed\n\n\ndef test_x():\n    pass\n"})

# 5b: Ctrl-C during collection: an undeclared wave in a module collected before one whose import takes 6 s
make("p5b", {"pytest.ini": INI, "test_a.py": UNDECLARED,
             "test_s.py": """
                import os
                import time
                from pathlib import Path

                Path(os.environ["MARK_DIR"], f"importing-{os.getpid()}").write_text("x")
                time.sleep(6)


                def test_s1():
                    pass
             """})

# 5c: a conftest whose pytest_sessionfinish raises in the workers; three modules, two waves, six tests
SF = """
    import os
    import pytest


    def pytest_sessionfinish(session):
        if os.environ.get("PYTEST_XDIST_WORKER"):
            raise RuntimeError("sessionfinish of the conftest raises in " + os.environ["PYTEST_XDIST_WORKER"])
"""
make("p5c", {"pytest.ini": INI2, "conftest.py": SF,
             "test_a.py": tests(("a1", "first"), ("a2", "first")),
             "test_b.py": tests(("b1", "first"), ("b2", "first")),
             "test_c.py": tests(("c1", "second"), ("c2", "second"))})
# the same with one module of the first wave whose tests take time (SLOW seconds each)
make("p5c_slow", {"pytest.ini": INI2, "conftest.py": SF,
                  "test_a.py": tests(("a1", "first"), ("a2", "first")),
                  "test_b.py": tests(("b1", "first"), ("b2", "first"), body='time.sleep(float(os.environ.get("SLOW", "0.5")))'),
                  "test_c.py": tests(("c1", "second"), ("c2", "second"))})
# another split of the three modules over the two waves: one module in the first wave, two in the second
make("p5c_122", {"pytest.ini": INI2, "conftest.py": SF,
                 "test_a.py": tests(("a1", "first"), ("a2", "first")),
                 "test_b.py": tests(("b1", "second"), ("b2", "second")),
                 "test_c.py": tests(("c1", "second"), ("c2", "second"))})

# 5d: a teardown error of a module-scoped fixture left over on a waiting worker after -x
make("p5d", {"pytest.ini": INI2,
             "test_a.py": """
                import pytest


                @pytest.fixture(scope="module")
                def resource():
                    yield
                    raise RuntimeError("teardown of the module fixture raises")


                @pytest.mark.wave("first")
                def test_a1(resource):
                    pass


                @pytest.mark.wave("second")
                def test_a2(resource):
                    pass
             """,
             "test_b.py": """
                import time
                import pytest


                @pytest.mark.wave("first")
                def test_b1():
                    time.sleep(1)
                    assert False
             """})

# 5e: -n 2 --maxfail=2 with one module that raises NameError and an undeclared wave collected before it
make("p5e", {"pytest.ini": INI,
             "conftest.py": """
                import os
                import time
                import pytest


                @pytest.hookimpl(tryfirst=True)
                def pytest_collection_finish(session):
                    # hold every worker back before the end of its collection
                    if os.environ.get("PYTEST_XDIST_WORKER") and os.environ.get("HOLD"):
                        time.sleep(float(os.environ["HOLD"]))
             """,
             "test_a.py": UNDECLARED, "test_n.py": "a_name_that_is_not_defined\n\n\ndef test_n1():\n    pass\n"})

# 5f and question 4: a worker (gw1 only) that ends its session by itself, in the way that MODE names
ENDS = """
    import os
    import time
    import pytest

    MODE = os.environ.get("MODE", "")
    GW1 = os.environ.get("PYTEST_XDIST_WORKER") == "gw1"
    WORKER = os.environ.get("PYTEST_XDIST_WORKER")


    def _code():
        code = MODE.split(":")[1]
        return None if code == "none" else int(code)


    def pytest_collection_modifyitems(config, items):
        if GW1 and MODE == "usage_mi":
            raise pytest.UsageError("a usage error of gw1 alone")
        if WORKER and os.environ.get("HOLD_" + WORKER):
            time.sleep(float(os.environ["HOLD_" + WORKER]))


    def pytest_collection_finish(session):
        if GW1 and MODE.startswith("exit_cf:"):
            pytest.exit("gw1 ends its session in pytest_collection_finish", returncode=_code())


    @pytest.hookimpl(tryfirst=True)
    def pytest_runtestloop(session):
        if GW1 and MODE.startswith("exit_rl:"):
            pytest.exit("gw1 ends its session in pytest_runtestloop", returncode=_code())


    @pytest.fixture(autouse=True)
    def ends():
        if GW1 and MODE.startswith("exit_fx:"):
            pytest.exit("gw1 ends its session in a fixture of a test", returncode=_code())
"""
# E1: two modules with tests in two waves, so that each worker has a group of the first wave; 5 tests
make("e1", {"pytest.ini": INI2, "conftest.py": ENDS,
            "test_a.py": tests(("a1", "first"), ("a2", "first"), ("a3", "second")),
            "test_b.py": tests(("b1", "first"), ("b2", "second"))})
# E2: one module in each of two waves; 4 tests
make("e2", {"pytest.ini": INI2, "conftest.py": ENDS,
            "test_a.py": tests(("a1", "first"), ("a2", "first")),
            "test_b.py": tests(("b1", "second"), ("b2", "second"))})
# E3: one wave only, two modules: gw1 ends holding a group while gw0 has no parked test
make("e3", {"pytest.ini": "[pytest]\nwaves = first\n", "conftest.py": ENDS,
            "test_a.py": tests(("a1", "first"), ("a2", "first")),
            "test_b.py": tests(("b1", "first"), ("b2", "first"))})
# E4: the tests left are all of the first wave, and the other worker parks on the second wave
make("e4", {"pytest.ini": INI2, "conftest.py": ENDS,
            "test_a.py": tests(("a1", "first"), ("a2", "first")),
            "test_b.py": tests(("b1", "first"), ("b2", "first")),
            "test_c.py": tests(("c1", "second"))})

# 5g: sequential runs that -x stops
make("p5g_last", {"pytest.ini": INI, "test_a.py": tests(("a1", "install")),
                  "test_z.py": "import a_module_that_is_not_installed\n"})
make("p5g_first", {"pytest.ini": INI, "test_0.py": "import a_module_that_is_not_installed\n",
                   "test_a.py": tests(("a1", "install"))})
# an undeclared wave beside a module that fails to import: collected before it, and after it
make("p5g_cfg_before", {"pytest.ini": INI, "test_a.py": UNDECLARED, "test_z.py": "import a_module_that_is_not_installed\n"})
make("p5g_cfg_after", {"pytest.ini": INI, "test_0.py": "import a_module_that_is_not_installed\n", "test_a.py": UNDECLARED})
print("made", sorted(p.name for p in ROOT.iterdir()))
