# Paths of the reviewer's machine are shortened: W is the folder of this review there, REVIEWER that of all reviews.  classes.py is run.py there, by
# which name the other two read it.
"""Projects in which a conftest puts something else in the place of a class of pytest, on several forms of the source.

run.py [JOBS]: every shape without pytest-waves, on the releases, on 24ee0a0, with the third patch and with the names kept.
"""
import itertools, os, pathlib, re, subprocess, sys, tempfile, concurrent.futures as cf
B = pathlib.Path("REVIEWER"); T3 = B / "work/third"; PY = B / "side/env/bin/python"
R = T3 / "me/repl"
SRC = {"none": None, "0.2.1": R / "src-v0.2.1/src", "24ee0a0": T3 / "w24/src", "patch": T3 / "t3/src", "kept": T3 / "f7/src"}
CLASSES = ["Session", "File", "Item", "Collector", "Directory", "Module", "Class", "Function", "Package"]
REPLACE = {
    "function": "import pytest\n_own = pytest.{0}\ndef {0}(*a, **k): return _own(*a, **k)\npytest.{0} = {0}\n",
    "subclass": "import pytest\nclass {0}(pytest.{0}):\n    pass\npytest.{0} = {0}\n",
}
PLAIN = {"test_a.py": "def test_1(): pass\nclass TestA:\n    def test_2(self): pass\n", "sub/test_b.py": "import pytest\n@pytest.mark.parametrize('n', [1, 2])\ndef test_3(n): pass\n"}
WAVES = {
    "pytest.ini": "[pytest]\nwaves =\n    one\n    two\nwaves_default = one\n",
    "test_a.py": """import pytest
pytestmark = pytest.mark.wave_group(by="module")
def test_1(): pass
class TestA:
    def test_2(self): pass
""",
    "sub/test_b.py": """import pytest
pytestmark = pytest.mark.wave("two")
@pytest.mark.wave_group(by="class", no_partial_selection=True)
class TestB:
    def test_3(self): pass
    def test_4(self): pass
@pytest.mark.wave_group(by="function")
@pytest.mark.parametrize('n', [1, 2])
def test_5(n): pass
@pytest.mark.wave_group("database", stop_on_failure=True)
def test_6(): pass
""",
}
OPTIONS = {"": [], "-n2": ["-n", "2"], "-k": ["-k", "test_1 or test_3 or test_4"], "-n2 -k": ["-n", "2", "-k", "test_1 or test_3 or test_4"]}
def one(job):
    project, files, cls, how, option, name = job
    with tempfile.TemporaryDirectory(dir=os.environ["TMPDIR"]) as top:
        top = pathlib.Path(top)
        (top / "p/sub").mkdir(parents=True); (top / "t").mkdir()
        for file, text in files.items(): (top / "p" / file).write_text(text)
        if "pytest.ini" not in files: (top / "p/pytest.ini").write_text("[pytest]\n")
        if cls: (top / "p/conftest.py").write_text(REPLACE[how].format(cls))
        env = {**os.environ, "TMPDIR": str(top / "t"), "PYTHONDONTWRITEBYTECODE": "1"}
        more = []
        if SRC[name]: env["PYTHONPATH"] = str(SRC[name])
        else:
            env.pop("PYTHONPATH", None); more = ["-p", "no:waves"]
        run = subprocess.run([PY, "-B", "-m", "pytest", "-p", "no:cacheprovider", "-q", *OPTIONS[option], *more], cwd=top / "p", env=env, capture_output=True, text=True, timeout=120)
        out = run.stdout + run.stderr
        last = [line for line in out.splitlines() if re.search(r"\b(passed|failed|errors?|skipped|no tests ran)\b.* in ", line)]
        why = [line for line in out.splitlines() if re.match(r"INTERNALERROR> \w*Error", line)]
        return job, run.returncode, re.sub(r" in [\d.]+s.*", "", last[-1].strip("= ")) if last else "", why[-1][15:110] if why else ""
jobs = []
for project, files in {"plain": PLAIN, "waves": WAVES}.items():
    for option in OPTIONS:
        for name in SRC:
            if project == "waves" and name in ("none", "0.2.1"): continue
            jobs.append((project, files, "", "", option, name))
            for cls, how in itertools.product(CLASSES, REPLACE): jobs.append((project, files, cls, how, option, name))
print(len(jobs), "runs")
results = {}
with cf.ThreadPoolExecutor(int(sys.argv[1]) if sys.argv[1:] else 10) as pool:
    for job, code, last, why in pool.map(one, jobs): results[(job[0], *job[2:])] = (code, last, why)
for project in ("plain", "waves"):
    names = [n for n in SRC if not (project == "waves" and n in ("none", "0.2.1"))]
    base = {o: results[(project, "", "", o, "24ee0a0")] for o in OPTIONS}
    print("==", project, "without a replacement:", {o: base[o][:2] for o in OPTIONS})
    for cls, how in itertools.product(CLASSES, REPLACE):
        for option in OPTIONS:
            row = {n: results[(project, cls, how, option, n)] for n in names}
            if any(r[:2] != base[option][:2] for r in row.values()):
                print(f"{project} {cls} {how} [{option}]")
                for n, r in row.items(): print(f"      {n:8} {'as without' if r[:2] == base[option][:2] else r}")
