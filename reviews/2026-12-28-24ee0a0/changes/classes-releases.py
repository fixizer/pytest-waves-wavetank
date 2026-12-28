# Paths of the reviewer's machine are shortened: W is the folder of this review there, REVIEWER that of all reviews.  classes.py is run.py there, by
# which name the other two read it.
"""old.py: projects with waves, in the forms that 0.1.0 to 0.2.1 know, with a class of pytest replaced; and a plugin given with -p that does so."""
import itertools, os, pathlib, re, subprocess, tempfile, concurrent.futures as cf
exec(pathlib.Path("run.py").read_text().split("OPTIONS = ")[0])
SRC = {"0.1.0": R / "src-v0.1.0/src", "0.2.0": R / "src-v0.2.0/src", "0.2.1": R / "src-v0.2.1/src", "24ee0a0": T3 / "w24/src", "patch": T3 / "t3/src"}
FILES = {"pytest.ini": "[pytest]\nwaves =\n    one\n    two\nwaves_default = one\n",
 "test_a.py": "import pytest\npytestmark = pytest.mark.wave_group(by='module')\ndef test_1(): pass\nclass TestA:\n    def test_2(self): pass\n",
 "sub/test_b.py": "import pytest\npytestmark = pytest.mark.wave('two')\n@pytest.mark.wave_group(by='class')\nclass TestB:\n    def test_3(self): pass\n@pytest.mark.wave_group(by='function')\n@pytest.mark.parametrize('n', [1, 2])\ndef test_5(n): pass\n"}
def one(job):
    name, cls, how, n, way = job
    with tempfile.TemporaryDirectory(dir=os.environ["TMPDIR"]) as top:
        top = pathlib.Path(top); (top / "p/sub").mkdir(parents=True); (top / "t").mkdir()
        for file, text in FILES.items(): (top / "p" / file).write_text(text)
        more = []
        if cls:
            (top / "p" / ("conftest.py" if way == "conftest" else "early.py")).write_text(REPLACE[how].format(cls))
            if way == "-p": more = ["-p", "early"]
        env = {**os.environ, "TMPDIR": str(top / "t"), "PYTHONDONTWRITEBYTECODE": "1", "PYTHONPATH": f"{SRC[name]}:{top / 'p'}"}
        run = subprocess.run([PY, "-B", "-m", "pytest", "-p", "no:cacheprovider", "-q", *more, *(["-n", str(n)] if n else [])], cwd=top / "p", env=env, capture_output=True, text=True, timeout=120)
        out = run.stdout + run.stderr
        last = [line for line in out.splitlines() if re.search(r"\b(passed|failed|errors?|skipped|no tests ran)\b.* in ", line)]
        return job, f"exit {run.returncode} " + (re.sub(r" in [\d.]+s.*", "", last[-1].strip("= ")) if last else "")
jobs = [(name, cls, how, n, way) for way in ("conftest", "-p") for cls, how in [("", ""), *itertools.product(CLASSES, REPLACE)] for n in (0, 2) for name in SRC]
res = {}
with cf.ThreadPoolExecutor(8) as pool:
    for job, said in pool.map(one, jobs): res[job] = said
for way in ("conftest", "-p"):
    for cls, how in [("", ""), *itertools.product(CLASSES, REPLACE)]:
        for n in (0, 2):
            row = {name: res[(name, cls, how, n, way)] for name in SRC}
            if not cls or len({*row.values()}) > 1 or not all("exit 0" in r for r in row.values()): print(way, cls, how, f"-n {n}", row)
