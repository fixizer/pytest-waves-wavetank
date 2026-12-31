"""More trials of the error for another plugin's scheduler (open item 29), beside check.py: the names in its text, tests that start or fail before
the tests are assigned, and pytest-threadlanes with the attribute that it misses.

more.py SRC_030 SRC_PROTOTYPE WORK PLUGINS PYTHON=NAME ...
SRC_PROTOTYPE is the code of 0.3.0 with prototype.patch.  PLUGINS has a directory for each plugin (pytest-timing, pytest-xdist-load-testing,
pytest-threadlanes), as `pip install --no-deps --target` makes it.  pytest-threadlanes is run with the interpreter named x380 alone (pytest-xdist 3.8.0).
Each project has the waves one and three; its tests write down that they ran."""
import os, pathlib, re, shutil, subprocess, sys

plain, prototype, work, plugins = map(pathlib.Path, sys.argv[1:5])
pythons = dict(reversed(arg.split("=")) for arg in sys.argv[5:])
RAN = "import os, pytest\ndef ran(name):\n    with open(os.environ['RAN'], 'a') as f: f.write(name + '\\n')\n"
TESTS = {"test_a.py": RAN + "pytestmark = pytest.mark.wave('one')\ndef test_a1(): ran('a1')\ndef test_a2(): ran('a2')\n", "test_c.py": RAN + "def test_c1(): ran('c1')\ndef test_c2(): ran('c2')\n",
    "pytest.toml": '[pytest]\nwaves = ["one", "three"]\nwaves_default = "three"\n'}


def run(name, src, python, files, args, plugin="", timeout=40):
    """Exit code, the tests that ran, the line of the error for another scheduler or else a telling one, and the last line."""
    d = work / re.sub(r"\W+", "_", name)
    shutil.rmtree(d, ignore_errors=True); (d / "p").mkdir(parents=True); (d / "tmp").mkdir()
    for n, text in {**TESTS, **files}.items(): (d / "p" / n).parent.mkdir(exist_ok=True); (d / "p" / n).write_text(text)
    path = os.pathsep.join([str(src), str(d / "p"), *([str(plugins / plugin)] if plugin else [])])
    env = {**os.environ, "PYTHONPATH": path, "PYTHONDONTWRITEBYTECODE": "1", "TMPDIR": str(d / "tmp"), "RAN": str(d / "ran.txt")}
    try:
        p = subprocess.run([python, "-m", "pytest", "-p", "no:cacheprovider", "-p", "no:warnings", "--color=no", "-ra", *args.split()], cwd=d / "p", env=env, capture_output=True, text=True, timeout=timeout)
        code, out = str(p.returncode), p.stdout + p.stderr
    except subprocess.TimeoutExpired as error:
        code, out = "none (stopped after 40 s)", (error.stdout or b"").decode()
    ran = (d / "ran.txt").read_text().split() if (d / "ran.txt").exists() else []
    lines = [line.replace(str(d / "p"), "PROJECT") for line in out.splitlines() if line.strip()]
    telling = next((l for l in lines if "in a way of its own" in l), None) or next((l for l in lines if re.search(r"no verdict|INTERNALERROR> \w+Error", l)), "")
    summary = re.sub(r" in \d+\.\d+s", "", next((l for l in reversed(lines) if re.search(r"passed|failed|error|no tests ran", l)), "")).strip("= ")
    return code, f"{len(ran)}: {' '.join(ran[:8])}{' ...' if len(ran) > 8 else ''}", re.sub(r"make_scheduler of \d{9,}", "make_scheduler of NUMBER", telling), summary


def table(title, cases, sources, names):
    print(f"\n== {title}")
    for case, (files, args, plugin) in cases.items():
        for source, src in sources.items():
            rows = {}
            for name in names: rows.setdefault(run(f"{case}-{source}-{name}", src, pythons[name], files, args, plugin), []).append(name)
            for (code, ran, telling, summary), who in rows.items():
                print(f"{case}   [{args}]\n    {source}, {', '.join(who)}: exit code {code}; ran {ran}; {summary}" + (f"\n        {telling}" if telling else ""), flush=True)


IMPORT = "import pytest\nfrom xdist.scheduler import LoadScheduling\n"
FIRST = IMPORT + "@pytest.hookimpl(tryfirst=True)\ndef pytest_xdist_make_scheduler(config, log): return LoadScheduling(config, log)\n"
PLAIN = IMPORT + "def pytest_xdist_make_scheduler(config, log): return LoadScheduling(config, log)\n"
WRAPPER = IMPORT + "@pytest.hookimpl(wrapper=True)\ndef pytest_xdist_make_scheduler(config, log):\n    yield\n    return LoadScheduling(config, log)\n"
OLD = IMPORT + "@pytest.hookimpl(hookwrapper=True)\ndef pytest_xdist_make_scheduler(config, log):\n    out = yield\n    out.force_result(LoadScheduling(config, log))\n"
OBJECT = IMPORT + "class P:\n    @pytest.hookimpl(tryfirst=True)\n    def pytest_xdist_make_scheduler(self, config, log): return LoadScheduling(config, log)\ndef pytest_configure(config): config.pluginmanager.register(P()%s)\n"
LOOKS = "import pytest\n@pytest.hookimpl(wrapper=True)\ndef pytest_xdist_make_scheduler(config, log): return (yield)\n"
TWICE = ("import pytest\n@pytest.hookimpl(wrapper=True)\ndef pytest_xdist_make_scheduler(config, log):\n    result = yield\n    if not hasattr(config, 'again'):\n"
    "        config.again = True\n        config.hook.pytest_xdist_make_scheduler(config=config, log=log)\n    return result\n")
SWAP = IMPORT + ("@pytest.hookimpl(tryfirst=True)\ndef pytest_xdist_node_collection_finished(node, ids):\n    d = node.config.pluginmanager.getplugin('dsession')\n    if type(d.sched) is not LoadScheduling:\n"
    "        old = d.sched; d.sched = LoadScheduling(node.config, d.log)\n        for n in old.nodes: d.sched.add_node(n)\n")
three = [name for name in pythons if name != "x380"]
table("The names in the error (the class is one of pytest-xdist itself, so it does not say who gave it)", {
    "a tryfirst hook of the conftest": ({"conftest.py": FIRST}, "-n2", ""), "a wrapper of the conftest": ({"conftest.py": WRAPPER}, "-n2", ""), "a wrapper of the old kind": ({"conftest.py": OLD}, "-n2", ""),
    "a plain hook of the conftest, asked after pytest-waves": ({"conftest.py": PLAIN}, "-n2", ""), "a module given with -p": ({"mine.py": FIRST}, "-n2 -p mine", ""),
    "a plain hook asked after pytest-waves, and a tryfirst one": ({"conftest.py": PLAIN, "mine.py": FIRST}, "-n2 -p mine", ""),
    "a wrapper that only looks, and a tryfirst hook": ({"conftest.py": LOOKS, "mine.py": FIRST}, "-n2 -p mine", ""), "an object without a name": ({"conftest.py": OBJECT % ""}, "-n2", ""),
    "an object with a name": ({"conftest.py": OBJECT % ", 'my-plugin'"}, "-n2", ""), "the attribute sched replaced, by no hook that gives a scheduler": ({"conftest.py": SWAP}, "-n1", ""),
    "a conftest in a directory that is asked for": ({"sub/conftest.py": FIRST, "sub/test_d.py": "def test_d(): pass\n"}, "-n2 sub", ""), "the hook called twice by a wrapper": ({"conftest.py": TWICE}, "-n2", ""),
    "pytest-timing": ({}, "-n2 --timing-cpus=4", "pytest-timing"), "pytest-xdist-load-testing": ({}, "-n2 --load-test", "pytest-xdist-load-testing"),
}, {"prototype": prototype}, three)
SLOW = "import pytest, time\ndef pytest_collection(session):\n    if getattr(session.config, 'workerinput', {}).get('workerid') == 'gw1': time.sleep(1.5)\n"
START = SLOW + "def pytest_collection_finish(session):\n    if hasattr(session.config, 'workerinput'): session.config.hook.pytest_runtest_logstart(nodeid=session.items[0].nodeid, location=('x', 0, 'x'))\n"
LOG = ("import pytest\ndef pytest_xdist_node_collection_finished(node, ids):\n    config = node.config\n    if hasattr(config, 'done'): return\n    config.done = True\n    name = %s\n"
    "    config.hook.pytest_runtest_logstart(nodeid=name, location=('x', 0, 'x'))\n"
    "    config.hook.pytest_runtest_logreport(report=pytest.TestReport(nodeid=name, location=('x', 0, 'x'), keywords={}, outcome=%r, longrepr=%r, when=%r))\n")
table("What a plugin logs before the tests are assigned", {
    "a worker logs the start of a test of the run in its collection": ({"conftest.py": START}, "-n2", ""),
    "the controller logs a start and a passed call of a test of the run": ({"conftest.py": LOG % ("ids[0]", "passed", None, "call")}, "-n2", ""),
    "the controller logs a start and a skipped setup of a test of the run": ({"conftest.py": LOG % ("ids[0]", "skipped", ("x", 1, "kept"), "setup")}, "-n2", ""),
    "the controller logs a failed call of something else": ({"conftest.py": LOG % ("'setup of the suite'", "failed", "it failed", "call")}, "-n2", ""),
    "the controller logs a failed call of a test of the run": ({"conftest.py": LOG % ("ids[0]", "failed", "it failed", "call")}, "-n2", ""),
}, {"0.3.0": plain, "prototype": prototype}, three)
if "x380" in pythons:
    def copy(name, src, edits):
        shutil.rmtree(work / name, ignore_errors=True); shutil.copytree(src, work / name)
        for file, old, new in edits:
            text = (work / name / "pytest_waves" / file).read_text()
            assert text.count(old) == 1, old
            (work / name / "pytest_waves" / file).write_text(text.replace(old, new))
        return work / name
    given = ("scheduler.py", "        self._unfinished: list[int] | None = None\n", "        self._unfinished: list[int] | None = None\n        self.numnodes = workers\n")
    alone = ("plugin.py", '''        if self._config.getini("waves") and (self._scheduler is None or node not in self._scheduler.nodes):  # PROTOTYPE (0.4.0)
            self._refuse_another_scheduler()
''', "")
    table("pytest-threadlanes 0.2.0 with pytest-xdist 3.8.0, as it is and with the attribute numnodes that it reads from the scheduler", {"--lanes=2": ({}, "-n2 --lanes=2", "pytest-threadlanes"), "without its option": ({}, "-n2", "pytest-threadlanes")}, {
        "0.3.0": plain, "prototype": prototype, "0.3.0 with numnodes": copy("src-030", plain, [given]), "prototype with numnodes": copy("src-prototype", prototype, [given]),
        "prototype with numnodes, the failed or left-out test alone": copy("src-alone", prototype, [given, alone])}, ["x380"])
