# Paths of the reviewer's machine are shortened: W is the folder of this review there, REVIEWER that of all reviews.
# h.py runs the projects; vanish.py and fake.py (with fake5.py) are 1.4 of the block, race.py, sched.py and alone.py 1.5.  f9 is there a clone of 24ee0a0
# with second.patch and third.patch, g4 one that has guard.patch as well, w24 one of 24ee0a0, and me/repl/src-v* have the source of the releases.
"""race.py RUNS SOURCE...: a fixture of the session that removes pytest-* from the temporary directory (each run has one of its own), one module for each
of eight workers, the last of which fails: how often a run loses a test.  SOURCE is none (no pytest-waves), 0.2.1, before, patch (third.patch) or guard
(guard.patch as well)."""
import sys; sys.path.insert(0, "W/me/hide/x")
import h, collections; from h import *
import concurrent.futures as cf
h.SRC |= {"before": T / "w24/src", "patch": T / "f9/src", "guard": T / "g4/src"}
CONF = "import glob, shutil, tempfile, pytest\n@pytest.fixture(scope='session', autouse=True)\ndef clean():\n    for d in glob.glob(tempfile.gettempdir() + '/pytest-*'): shutil.rmtree(d, ignore_errors=True)\n"
N = 8
FILES = {"pytest.ini": "[pytest]\nwaves = main\n", "conftest.py": CONF} | {f"test_{i}.py": "import pytest\npytestmark = pytest.mark.wave('main')\ndef test_%d(): %s\n" % (i, "assert False" if i == N - 1 else "pass") for i in range(N)}
runs = int(sys.argv[1])
for src in sys.argv[2:]:
    with cf.ThreadPoolExecutor(4) as pool:
        got = collections.Counter(f"{r[0]} {r[1]}" for r in pool.map(lambda _: run(FILES, src, "3.15", ["-n", str(N)], seconds=60), range(runs)))
    print(src); [print("    %4d  %s" % (n, what)) for what, n in got.most_common()]
