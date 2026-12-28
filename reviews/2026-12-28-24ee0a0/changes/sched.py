# Paths of the reviewer's machine are shortened: W is the folder of this review there, REVIEWER that of all reviews.
# h.py runs the projects; vanish.py and fake.py (with fake5.py) are 1.4 of the block, race.py, sched.py and alone.py 1.5.  f9 is there a clone of 24ee0a0
# with second.patch and third.patch, g4 one that has guard.patch as well, w24 one of 24ee0a0, and me/repl/src-v* have the source of the releases.
"""sched.py: a conftest that gives pytest-xdist a scheduler of its own, in a project that declares waves: in a plain hook, a tryfirst one and a wrapper; each
release, the patches ("patch" is third.patch, "guard" that and guard.patch) and no pytest-waves"""
import sys; sys.path.insert(0, "W/me/hide/x")
import h; from h import *
R = T / "me/repl"; h.SRC |= {v: R / f"src-v{v}/src" for v in ("0.1.0", "0.2.0", "0.2.1")} | {"before": T / "w24/src", "patch": T / "f9/src", "guard": T / "g4/src"}
CONF = """
import pytest
from xdist.scheduler import LoadFileScheduling, LoadScheduling, LoadScopeScheduling
@pytest.hookimpl({how})
def pytest_xdist_make_scheduler(config, log):
    {first}
    return {which}(config, log)
"""
A = 'import pytest\npytestmark = pytest.mark.wave("setup")\ndef test_a(): pass\n'
B = 'import pytest\npytestmark = pytest.mark.wave("main")\ndef test_b(): assert False\n'
INI = "[pytest]\nwaves = setup main\n"
TWO = {"pytest.ini": INI, "test_a.py": A, "test_b.py": B}
MANY = {"pytest.ini": INI, "test_a.py": A + "def test_a2(): pass\n", "test_b.py": B + "def test_b2(): pass\n"}
jobs = []
for size, files in {"2 tests": TWO, "4 tests": MANY}.items():
    for how in "", "tryfirst=True", "wrapper=True":
        for which in "LoadScheduling", "LoadScopeScheduling", "LoadFileScheduling":
            for n in "1", "2":
                for src in "none", "0.1.0", "0.2.0", "0.2.1", "before", "patch", "guard":
                    jobs.append((f"{size} | {how or 'plain'} {which} | -n {n} | {src}", dict(files=files | {"conftest.py": CONF.format(how=how, which=which, first="yield" if "wrapper" in how else "pass")}, src=src, py="3.15", args=["-n", n])))
table(jobs, 6)
