"""The reviewer's own trials of what the report on open item 29 says (reports/sched.md), with stand-ins written anew.

check.py SRC_030 SRC_RULE SRC_PROTOTYPE WORK PYTHON[=NAME] ...
SRC_RULE is the code of 0.3.0 with the patch of 2026-12-31-0.4.0-trials (the rule alone), SRC_PROTOTYPE with prototype.patch (the rule, the failed or
left-out test, and the names).
Every case is a project with three waves whose tests write down that they ran, and a conftest that stands in for a plugin.  Printed for each
environment and each of the three sources: the exit code, S if the error for another scheduler came (with the class it names), the number of tests that
ran, and the last line that says something."""
import concurrent.futures, os, pathlib, re, shutil, subprocess, sys

sources = dict(zip(("0.3.0", "rule", "both"), map(pathlib.Path, sys.argv[1:4])))
work = pathlib.Path(sys.argv[4]).resolve()
pythons = [(arg.split("=")[1] if "=" in arg else arg, arg.split("=")[0]) for arg in sys.argv[5:]]

RAN = "import os, pytest\ndef ran(name):\n    with open(os.environ['RAN'], 'a') as f: f.write(name + '\\n')\n"
TESTS = {
    "test_a.py": RAN + "pytestmark = pytest.mark.wave('one')\ndef test_a1(): ran('a1')\ndef test_a2(): ran('a2')\n",
    "test_b.py": RAN + "pytestmark = pytest.mark.wave('two')\ndef test_b1(): ran('b1')\ndef test_b2(): ran('b2')\n",
    "test_c.py": RAN + "def test_c1(): ran('c1')\ndef test_c2(): ran('c2')\n",
}
INI = '[pytest]\nwaves = ["one", "two", "three"]\nwaves_default = "three"\n'
OWN = "import pytest\nfrom xdist.scheduler import LoadScheduling\nclass Own(LoadScheduling): pass\n"
FIRST = OWN + "@pytest.hookimpl(tryfirst=True)\ndef pytest_xdist_make_scheduler(config, log): return Own(config, log)\n"
WRAPPER = OWN + "@pytest.hookimpl(wrapper=True)\ndef pytest_xdist_make_scheduler(config, log):\n    yield\n    return Own(config, log)\n"
AROUND = "import pytest\nfrom xdist.scheduler import LoadScheduling\n%s\n@pytest.hookimpl(wrapper=True)\ndef pytest_xdist_make_scheduler(config, log):\n    return Shape((yield), config, log)\n"
PASS_ON = "class Shape:\n    def __init__(self, inner, config, log): self.inner = inner; self.wait = []\n    def __getattr__(self, name): return getattr(self.inner, name)\n"
BESIDE = "class Shape(LoadScheduling):\n    def __init__(self, inner, config, log): super().__init__(config, log); self.inner = inner\n"
DOWN = ("import os, time\ndef pytest_collection(session):\n    w = getattr(session.config, 'workerinput', {}).get('workerid')\n    if w == '%s':\n        time.sleep(%s); os._exit(9)\n"
        "    if w == '%s': time.sleep(%s)\n")
BEFORE, AFTER = DOWN % ("gw0", 0, "gw1", 1.5), DOWN % ("gw1", 1.5, "none", 0)

CASES = {  # name: (conftest, arguments, other files)
    # 1.1 around that of pytest-waves, and everything is handed on
    "around, all at once": (AROUND % PASS_ON, "-n2", {}),
    "around, a worker with its list": (AROUND % (PASS_ON + "    def add_node(self, node): self.wait.append(node)\n    @property\n    def nodes(self): return self.wait + self.inner.nodes\n"
        "    def add_node_collection(self, node, *more): self.wait.remove(node); self.inner.add_node(node); self.inner.add_node_collection(node, *more)\n"
        "    def remove_node(self, node): return self.wait.remove(node) if node in self.wait else self.inner.remove_node(node)\n"), "-n2", {}),
    "around, a worker in an object": (AROUND % ("class Box:\n    def __init__(self, node): self.node = node\n    def __getattr__(self, name): return getattr(self.node, name)\n" + PASS_ON.replace("self.wait = []", "self.boxes = {}")
        + "    @property\n    def nodes(self): return list(self.boxes)\n    def add_node(self, node): self.boxes[node] = Box(node); self.inner.add_node(self.boxes[node])\n"
        "    def add_node_collection(self, node, *more): self.inner.add_node_collection(self.boxes[node], *more)\n    def mark_test_complete(self, node, *more): self.inner.mark_test_complete(self.boxes[node], *more)\n"
        "    def remove_node(self, node): return self.inner.remove_node(self.boxes.pop(node))\n"), "-n2", {}),
    # 1.2, 1.3 a worker goes down before the first list, and after it
    "down before, asked first": (BEFORE + FIRST, "-n2", {}), "down before, wrapper": (BEFORE + WRAPPER, "-n2", {}), "down before, none": (BEFORE, "-n2", {}),
    "down after, asked first": (AFTER + FIRST, "-n2", {}), "down after, wrapper": (AFTER + WRAPPER, "-n2", {}), "down after, none": (AFTER, "-n2", {}),
    # 1.4 the workers are handed on, the tests are not
    "beside, add_node": (AROUND % (BESIDE + "    def add_node(self, node): super().add_node(node); self.inner.add_node(node)\n"), "-n2", {}),
    "beside, add_node and lists": (AROUND % (BESIDE + "    def add_node(self, node): super().add_node(node); self.inner.add_node(node)\n    def add_node_collection(self, node, *more): super().add_node_collection(node, *more); self.inner.add_node_collection(node, *more)\n"), "-n2", {}),
    "beside, all but schedule": (AROUND % (PASS_ON + "    def schedule(self):\n        one, *rest = self.inner.nodes\n        one.send_runtest_some(list(range(6))); one.shutdown()\n        for node in rest: node.shutdown()\n"), "-n2", {}),
    "beside, one test each": (AROUND % (BESIDE + "    def add_node(self, node): super().add_node(node); self.inner.add_node(node)\n"), "-n2 test_a.py::test_a1 test_b.py::test_b1", {}),
    "beside, plans as well": (AROUND % (PASS_ON + "    def schedule(self):\n        self.inner.schedule()\n        for node in self.inner.nodes: node.send_runtest_some([5, 4])\n"), "-n2", {}),
    # 1.6 workers without -n
    "asked first, --tx": (FIRST, "-d --tx 2*popen", {}), "asked first, -n0": (FIRST, "-n0", {}), "asked first, no -n": (FIRST, "", {}),
    # 1.7 the scheduler in use is another one after the first list
    "swapped, -n1": (OWN + "@pytest.hookimpl(tryfirst=True)\ndef pytest_xdist_node_collection_finished(node, ids):\n    d = node.config.pluginmanager.getplugin('dsession')\n    if not isinstance(d.sched, Own):\n"
        "        old = d.sched; d.sched = Own(node.config, d.log)\n        for n in old.nodes: d.sched.add_node(n)\n", "-n1", {}),
    # 2.1 what the new error comes before
    "asked first, wrong node id": (FIRST, "-n2 test_a.py::nope", {}), "none, wrong node id": ("", "-n2 test_a.py::nope", {}),
    "asked first, hook's error": (FIRST + "def pytest_collection_modifyitems(): raise pytest.UsageError('of a hook')\n", "-n2", {}), "asked first, no test": (FIRST, "-n2 -k nothing", {}),
    "asked first, other lists": (FIRST + "def pytest_collection_modifyitems(config, items):\n    if getattr(config, 'workerinput', {}).get('workerid') == 'gw1': del items[0]\n", "-n2", {}),
    # 5 that worker, not any
    "only the first worker": (AROUND % (BESIDE + "    def add_node(self, node):\n        super().add_node(node)\n        if not self.inner.nodes: self.inner.add_node(node)\n"), "-n2", {}),
    # what the second check must leave alone
    "a plugin logs a start": ("import pytest\ndef pytest_xdist_node_collection_finished(node, ids): node.config.hook.pytest_runtest_logstart(nodeid='setup of the suite', location=('x', 0, 'x'))\n", "-n2", {}),
    "a worker logs a start": ("def pytest_collection_finish(session):\n    if hasattr(session.config, 'workerinput'): session.config.hook.pytest_runtest_logstart(nodeid='setup of the suite', location=('x', 0, 'x'))\n", "-n2", {}),
    "a failure in the first wave": ("", "-n2", {"test_a.py": TESTS["test_a.py"] + "def test_a3(): assert 0\n"}),
}


def run(case, source, python):
    conf, args, files = CASES[case]
    name = re.sub(r"\W+", "_", f"{case}-{source}-{python[0]}")
    d = work / name
    shutil.rmtree(d, ignore_errors=True); (d / "p").mkdir(parents=True); (d / "tmp").mkdir()
    for n, text in {"pytest.toml": INI, "conftest.py": conf, **TESTS, **files}.items(): (d / "p" / n).write_text(text)
    env = {**os.environ, "PYTHONPATH": str(sources[source]), "PYTHONDONTWRITEBYTECODE": "1", "TMPDIR": str(d / "tmp"), "RAN": str(d / "ran.txt")}
    try:
        p = subprocess.run([python[1], "-m", "pytest", "-p", "no:cacheprovider", "--color=no", "-ra", *args.split()], cwd=d / "p", env=env, capture_output=True, text=True, timeout=60)
        code, out = p.returncode, p.stdout + p.stderr
    except subprocess.TimeoutExpired as error:
        code, out = "hangs", (error.stdout or b"").decode()
    (d / "out.txt").write_text(out)
    ran = (d / "ran.txt").read_text().split() if (d / "ran.txt").exists() else []
    said = re.search(r"in a way of its own(?:, with the scheduler ([\w.]+))?", out)
    lines = [l for l in out.splitlines() if l.strip()]
    telling = next((l for l in reversed(lines) if re.search(r"INTERNALERROR> \w+Error|no verdict|went down|ERROR: ", l) and "way of its own" not in l), "")
    return f"{code!s:>5} {'S ' + (said[1] or 'no class') if said else '-':24} ran {len(ran)}  {lines[-1][:70] if lines else '':70} {telling[:110]}"


jobs = [(case, source, python) for case in CASES for source in sources for python in pythons]
with concurrent.futures.ThreadPoolExecutor(10) as pool: results = dict(zip(jobs, pool.map(lambda job: run(*job), jobs)))
for case in CASES:
    print(f"== {case}   [{CASES[case][1]}]")
    for source in sources:
        rows = {}
        for python in pythons: rows.setdefault(re.sub(r"in \d+\.\d+s", "", results[case, source, python]), []).append(python[0])
        for row, names in rows.items(): print(f"  {source:7} {','.join(names):16} {row.rstrip()}")
