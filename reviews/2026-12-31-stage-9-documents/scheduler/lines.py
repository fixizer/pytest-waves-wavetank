"""My own runs of the lines of architecture section 6 for open item 29: SRC_030 SRC_PROTO WORK PYTHON=NAME[=PLUGGY] ...   (4 at a time)"""
import concurrent.futures, os, pathlib, re, shutil, signal, subprocess, sys, time
src = {"0.3.0": sys.argv[1], "both": sys.argv[2]}
work = pathlib.Path(sys.argv[3]).resolve(); shutil.rmtree(work, ignore_errors=True)
pys = [a.split("=") for a in sys.argv[4:]]
INI = '[pytest]\nwaves = ["one", "two"]\nwaves_default = "two"\n'
RAN = "import os, pytest\ndef ran(n):\n    with open(os.environ['RAN'], 'a') as f: f.write(n + ' ')\n"
T = {"test_a.py": RAN + "pytestmark = pytest.mark.wave('one')\ndef test_a1(): ran('a1')\ndef test_a2(): ran('a2')\n",
     "test_b.py": RAN + "def test_b1(): ran('b1')\ndef test_b2(): ran('b2')\n"}
OWN = "import pytest\nfrom xdist.scheduler import LoadScheduling\nclass Own(LoadScheduling): pass\n"
FIRST = OWN + "@pytest.hookimpl(tryfirst=True)\ndef pytest_xdist_make_scheduler(config, log): return Own(config, log)\n"
BAD = {"test_z.py": "import nothing_of_that_name\n"}
SLOW = "import pytest, time\ndef pytest_collection(session):\n    if hasattr(session.config, 'workerinput'): time.sleep(4)\n"
KI = "def pytest_collection_modifyitems(config):\n    if hasattr(config, 'workerinput'): raise KeyboardInterrupt\n"
NODS = FIRST + ("def pytest_xdist_setupnodes(config, specs):\n    p = config.pluginmanager.get_plugin('dsession'); config._ds = p\n"
  "@pytest.hookimpl(tryfirst=True)\ndef pytest_xdist_node_collection_finished(node, ids):\n    c = node.config\n    p = c.pluginmanager.get_plugin('dsession')\n    if p is not None: %s\n")
LATER = OWN + ("class P:\n    @pytest.hookimpl(tryfirst=True, wrapper=True)\n    def pytest_xdist_make_scheduler(self, config, log):\n        yield\n        return Own(config, log)\n"
  "@pytest.hookimpl(trylast=True)\ndef pytest_configure(config): config.pluginmanager.register(P(), 'later')\n")
PLAIN = OWN + "def pytest_xdist_make_scheduler(config, log): return Own(config, log)\n"
PLAINFIRST = OWN + "class P:\n    def pytest_xdist_make_scheduler(self, config, log): return Own(config, log)\n@pytest.hookimpl(trylast=True)\ndef pytest_configure(config): config.pluginmanager.register(P(), 'plain-later')\n"
TWO = OWN + ("class A:\n    @pytest.hookimpl(tryfirst=True)\n    def pytest_xdist_make_scheduler(self, config, log): return Own(config, log)\n"
  "class B:\n    @pytest.hookimpl(wrapper=True)\n    def pytest_xdist_make_scheduler(self, config, log): return (yield)\n"
  "class C:\n    def pytest_xdist_make_scheduler(self, config, log): return None\n"
  "@pytest.hookimpl(tryfirst=True)\ndef pytest_configure(config):\n    r = config.pluginmanager.register; r(A(), 'gives'); r(B(), 'looks'); r(C(), 'plain-before')\n")
CASES = {
 "tryfirst": (FIRST, "-n2", {}), "tryfirst, one worker": (FIRST, "-n1", {}), "tryfirst wrapper registered later": (LATER, "-n2", {}),
 "a plain hook asked before (registered later)": (PLAINFIRST, "-n2", {}), "a plain hook of the conftest": (PLAIN, "-n2", {}),
 "three hooks: gives, looks, plain before": (TWO, "-n2", {}),
 "undeclared wave": (FIRST, "-n2", {"test_b.py": "import pytest\n@pytest.mark.wave('nope')\ndef test_b1(): pass\n"}),
 "undeclared wave, no other scheduler": ("", "-n2", {"test_b.py": "import pytest\n@pytest.mark.wave('nope')\ndef test_b1(): pass\n"}),
 "module fails": (FIRST, "-n2", BAD), "module fails, continue": (FIRST, "-n2 --continue-on-collection-errors", BAD),
 "module fails, -x": (FIRST, "-n2 -x", BAD), "module fails, --maxfail=1": (FIRST, "-n2 --maxfail=1", BAD), "module fails, --maxfail=2": (FIRST, "-n2 --maxfail=2", BAD),
 "--no-waves": (FIRST, "-n2 --no-waves", {}), "--waves-plan": (FIRST, "-n2 --waves-plan", {}),
 "KeyboardInterrupt in the workers' collection": (FIRST + KI, "-n2", {}), "KeyboardInterrupt, no other scheduler": (KI, "-n2", {}),
 "SIGINT to the controller while the workers collect": (SLOW + FIRST, "-n2", {}),
 "dsession taken away": (NODS % "c.pluginmanager.unregister(p)", "-n2", {}), "sched taken away": (NODS % "del p.sched", "-n2", {}),
 "--tx without -n": (FIRST, "-d --tx 2*popen", {}), "no waves declared": (FIRST, "-n2", {"pytest.toml": "[pytest]\n", "test_a.py": "def test_a1(): pass\n", "test_b.py": "def test_b1(): pass\n"}),
}
def run(job):
    case, s, (py, name, *plug) = job
    conf, args, files = CASES[case]
    d = work / re.sub(r"\W+", "_", f"{case}-{s}-{name}"); (d / "p").mkdir(parents=True); (d / "t").mkdir()
    for n, t in {"pytest.toml": INI, "conftest.py": conf, **T, **files}.items(): (d / "p" / n).write_text(t)
    env = {k: v for k, v in os.environ.items() if not k.startswith("PYTEST")}
    env.update(PYTHONPATH=os.pathsep.join([src[s], *plug]), PYTHONDONTWRITEBYTECODE="1", TMPDIR=str(d / "t"), RAN=str(d / "ran"))
    with open(d / "out", "w") as f:
        p = subprocess.Popen([py, "-m", "pytest", "-p", "no:cacheprovider", "--color=no", "-ra", *args.split()], cwd=d / "p", env=env, stdout=f, stderr=f)
        if case.startswith("SIGINT"): time.sleep(2.5); p.send_signal(signal.SIGINT)
        try: code = p.wait(60)
        except subprocess.TimeoutExpired: p.kill(); code = "hangs"
    out = (d / "out").read_text().replace(str(d / "p"), "PROJECT")
    lines = [l for l in out.splitlines() if l.strip()]
    tell = [l for l in lines if re.search(r"way of its own|^ERROR: |INTERNALERROR> \w+(Error|Interrupt)|stopping after|KeyboardInterrupt", l)]
    ran = (d / "ran").read_text().split() if (d / "ran").exists() else []
    return f"{code}  ran {len(ran)}  {re.sub(r' in [0-9.]+s', '', lines[-1]).strip('= ') if lines else ''}  | " + " / ".join(dict.fromkeys(t[:330] for t in tell[:2]))
jobs = [(c, s, tuple(p)) for c in CASES for s in src for p in pys]
with concurrent.futures.ThreadPoolExecutor(3) as pool: got = dict(zip(jobs, pool.map(run, jobs)))
for c in CASES:
    print(f"== {c}  [{CASES[c][1]}]")
    for s in src:
        rows = {}
        for p in pys: rows.setdefault(got[c, s, tuple(p)], []).append(p[1])
        for r, w in rows.items(): print(f"   {s:6} {','.join(w):28} {r}")
