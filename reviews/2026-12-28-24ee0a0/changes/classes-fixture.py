# Paths of the reviewer's machine are shortened: W is the folder of this review there, REVIEWER that of all reviews.  classes.py is run.py there, by
# which name the other two read it.
"""fixture.py: a fixture of a module or of the session puts a mock in the place of a class of pytest, while the tests run."""
import concurrent.futures as cf, os, pathlib, re, subprocess, tempfile
exec(pathlib.Path("run.py").read_text().split("OPTIONS = ")[0])
SRC = {"none": None, "0.1.0": R / "src-v0.1.0/src", "0.2.1": R / "src-v0.2.1/src", "24ee0a0": T3 / "w24/src", "patch": T3 / "t3/src"}
CLASSES = ["Session", "Item", "File", "Collector", "Directory", "Package", "Module", "Class", "Function", "TestReport", "CollectReport", "UsageError"]
CONF = """
from unittest import mock
import pytest
@pytest.fixture(scope="{scope}")
def fake():
    with mock.patch("pytest.{name}") as one:
        yield one
"""
PLAIN = {"test_a.py": "def test_1(fake): pass\ndef test_2(): pass\n", "test_b.py": "def test_3(): pass\nclass TestB:\n    def test_4(self): pass\n"}
WAVES = {"pytest.ini": "[pytest]\nwaves =\n    one\n    two\n    three\nwaves_default = one\nwaves_continue_on_failure = one\n",
 "test_a.py": "import pytest\npytestmark = pytest.mark.wave_group(by='module', stop_on_failure=True)\ndef test_1(fake): pass\ndef test_2(): assert 0\ndef test_3(): pass\n",
 "test_b.py": "import pytest\npytestmark = pytest.mark.wave('two')\n@pytest.mark.wave_group(by='class')\nclass TestB:\n    def test_4(self): pass\ndef test_5(): assert 0\n",
 "test_c.py": "import pytest\npytestmark = pytest.mark.wave('three')\ndef test_6(): pass\ndef test_7(): pass\n"}
def one(job):
    name, cls, scope, n, kind = job
    if name == "none" and kind == "waves": return job, "-"
    with tempfile.TemporaryDirectory(dir=os.environ["TMPDIR"]) as top:
        top = pathlib.Path(top); (top / "p").mkdir(parents=True); (top / "t").mkdir()
        for file, text in (PLAIN if kind == "plain" else WAVES).items(): (top / "p" / file).write_text(text if cls else text)
        (top / "p/conftest.py").write_text(CONF.format(scope=scope, name=cls) if cls else "import pytest\n@pytest.fixture\ndef fake(): pass\n")
        env = {**os.environ, "TMPDIR": str(top / "t"), "PYTHONDONTWRITEBYTECODE": "1", "PYTHONPATH": str(SRC[name] or "")}
        run = subprocess.run([PY, "-B", "-m", "pytest", "-p", "no:cacheprovider", "-q", *(["-p", "no:waves"] if name == "none" else []), *(["-n", str(n)] if n else [])], cwd=top / "p", env=env, capture_output=True, text=True, timeout=120)
        out = run.stdout + run.stderr
        last = [line for line in out.splitlines() if re.search(r"\b(passed|failed|errors?|skipped|no tests ran)\b.* in ", line)]
        return job, f"exit {run.returncode} " + (re.sub(r" in [\d.]+s.*", "", last[-1].strip("= ")) if last else "")
jobs = [(name, cls, scope, n, kind) for kind in ("plain", "waves") for cls, scope in [("", ""), *((c, s) for c in CLASSES for s in ("module", "session"))] for n in (0, 1, 2) for name in SRC]
res = {}
with cf.ThreadPoolExecutor(9) as pool:
    for job, said in pool.map(one, jobs): res[job] = said
print(len(jobs), "runs")
for kind in ("plain", "waves"):
    base = {n: res[("patch", "", "", n, kind)] for n in (0, 1, 2)}
    print(kind, "without a replacement:", base)
    for cls in CLASSES:
        for scope in ("module", "session"):
            for n in (0, 1, 2):
                row = {name: res[(name, cls, scope, n, kind)] for name in SRC}
                odd = {name: said for name, said in row.items() if said not in (base[n], "-")}
                if odd: print(kind, cls, scope, f"-n {n}", odd)
