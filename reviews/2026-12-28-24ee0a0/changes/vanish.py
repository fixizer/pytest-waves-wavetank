# Paths of the reviewer's machine are shortened: W is the folder of this review there, REVIEWER that of all reviews.
# h.py runs the projects; vanish.py and fake.py (with fake5.py) are 1.4 of the block, race.py, sched.py and alone.py 1.5.  f9 is there a clone of 24ee0a0
# with second.patch and third.patch, g4 one that has guard.patch as well, w24 one of 24ee0a0, and me/repl/src-v* have the source of the releases.
"""vanish.py [+WORDS] [SRC ...]: what makes the verdict of a wave vanish for a worker, and which releases lose a failing test without a word"""
import sys; sys.path.insert(0, "W/me/hide/x")
import h; from h import *
h.SRC |= {"0.1.0": T / "me/repl/src-v0.1.0/src", "before": T / "w24/src", "patch": T / "f9/src", "guard": T / "g4/src"}
FK = {"3.11": T / "fakefs/v311/bin/python", "3.15": T / "fakefs/v315/bin/python"}
INI = "[pytest]\nwaves = setup main\n"
HEAD = "import glob, os, shutil, tempfile, pytest\npytestmark = pytest.mark.wave('setup')\n"
MAIN = HEAD.replace("setup", "main")
B = 'import pytest\n@pytest.mark.wave("main")\ndef test_3(): pass\n'
EMPTY = "    for d in glob.glob(tempfile.gettempdir() + '/*'): shutil.rmtree(d, ignore_errors=True)\n"
OLD = "    for d in glob.glob(tempfile.gettempdir() + '/pytest-*'): shutil.rmtree(d, ignore_errors=True)\n"
ROOT = "@pytest.fixture(scope='module', autouse=True)\ndef root(tmp_path_factory):\n    d = tmp_path_factory.mktemp('root'); here = os.open('/', os.O_RDONLY)\n    os.chroot(d); os.chdir('/')\n    yield\n    os.fchdir(here); os.chroot('.')\ndef test_1(): pass\ndef test_2(): assert False\n"
CWD = '\n@pytest.fixture(scope="module", autouse=True)\ndef elsewhere(tmp_path_factory):\n    before = os.getcwd(); os.chdir(tmp_path_factory.mktemp("data"))\n    yield\n    os.chdir(before)\ndef test_1(): pass\ndef test_2(): assert False\n'
FAKE = """import os, pytest
from pyfakefs.fake_filesystem_unittest import Patcher
pytestmark = pytest.mark.wave("setup")

@pytest.fixture(scope="module", autouse=True)
def files():
    with Patcher() as patcher:
        patcher.fs.add_real_directory(os.path.dirname(__file__))
        patcher.fs.create_file("/data/one.txt", contents="1")
        yield

def test_1(): assert open("/data/one.txt").read() == "1"
def test_2(): assert not os.path.exists("/data/one.txt"), "this test fails"
"""
CASES = {
 "a test empties the temporary directory, its wave is the last": ({"test_a.py": MAIN + "def test_1():\n" + EMPTY + "def test_2(): assert False\n"}, {}, []),
 "the same after an earlier wave that passed": ({"test_0.py": HEAD + "def test_0(): pass\n", "test_a.py": MAIN + "def test_1():\n" + EMPTY + "def test_2(): assert False\n"}, {}, []),
 "the same, two modules": ({"test_a.py": MAIN + "def test_1():\n" + EMPTY + "def test_2(): pass\n", "test_c.py": MAIN + "def test_3(): pass\ndef test_4(): assert False\n"}, {}, []),
 "a test empties it, a wave follows": ({"test_a.py": HEAD + "def test_1():\n" + EMPTY + "def test_2(): assert False\n", "test_b.py": B}, {}, []),
 "a test removes the old directories pytest-*": ({"test_a.py": MAIN + "def test_1():\n" + OLD + "def test_2(): assert False\n"}, {}, []),
 "a fixture of the session empties it, one wave": ({"conftest.py": "import glob, shutil, tempfile, pytest\n@pytest.fixture(scope='session', autouse=True)\ndef clean():\n" + EMPTY, "test_a.py": MAIN + "def test_1(): pass\ndef test_2(): pass\ndef test_3(): assert False\n"}, {}, []),
 "a fixture of the session empties it, a module for each worker": ({"conftest.py": "import glob, shutil, tempfile, time, pytest\n@pytest.fixture(scope='session', autouse=True)\ndef clean():\n" + EMPTY, "test_a.py": MAIN + "def test_1(): pass\n", "test_b.py": MAIN + "def test_2(): assert False\n", "test_c.py": MAIN + "def test_3(): pass\n"}, {}, []),
 "a fixture of a module changes the root": ({"test_a.py": HEAD + ROOT, "test_b.py": B}, {}, []),
 "TMPDIR=. and a fixture that changes the directory": ({"test_a.py": HEAD + CWD, "test_b.py": B}, dict(tmp=lambda top: ".", before=lambda top: (top / "p/t").mkdir()), []),
 "pyfakefs started by a fixture, its plugin off, -s": ({"test_a.py": FAKE, "test_b.py": B}, dict(env={"PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1"}, fake=True), ["-s", "-p", "xdist", "-p", "xdist.looponfail"]),
}
only = [a for a in sys.argv[1:] if a.startswith("+")]; srcs = [a for a in sys.argv[1:] if not a.startswith("+")] or ["none", "0.1.0", "0.2.1", "before", "patch", "guard"]
jobs = []; labels = []
for case, (files, more, args) in CASES.items():
    if only and not any(o[1:] in case for o in only): continue
    for py in ("3.11", "3.15"):
        for n in (["-n", "1"], ["-n", "2"]):
            for src in srcs:
                kw = dict(more); fake = kw.pop("fake", False)
                if fake: h.PY["f" + py] = FK[py]
                if fake and src != "none": extra = ["-p", "pytest_waves.plugin"]
                else: extra = []
                jobs.append((case, py, n[1], src, dict(files={"pytest.ini": INI + ("markers =\n    wave\n" if fake else "")} | files, src=src, py=("f" + py if fake else py), args=[*args, *extra, *n], seconds=40, **kw)))
import concurrent.futures as cf
rows = {}
with cf.ThreadPoolExecutor(8) as pool:
    for (case, py, n, src, kw), r in zip(jobs, pool.map(lambda j: run(**j[4]), jobs)):
        why = [l for l in r[2].splitlines() if re.match(r"INTERNALERROR> [\w.]*(Error|Exception|Exit)", l) or l.startswith("ERROR:")]
        rows.setdefault((case, py, n), {})[src] = f"{r[0]} {r[1]}" + (f" [{why[-1][:60]}]" if why else "") + (" LEFT" if r[3] else "")
for (case, py, n), r in rows.items():
    print(f"{case} | {py} | -n {n}")
    same = {}
    for s, v in r.items(): same.setdefault(v, []).append(s)
    for v, s in same.items(): print(f"     {' '.join(s):36} {v}")
