"""hooks.py SRC FIRST COUNT [JOBS]: random projects in which a hook changes the tests after pytest-waves has put them in order and
before the first test, and in which a hook may change the node ids of all tests while they run, against a model of the rules.

SRC is the directory of the package pytest_waves; PY has pytest and pytest-xdist (without it: this Python).  Each project runs in
one process and with -n 2.  A line for each run that ends otherwise than the model says; at the end how often each kind of change
was an error and was none.

The model.  Three waves; each file is a group (by="module") of one wave.  pytest-waves puts the tests in the order of the waves,
in a wave in that of the files.  After the change (where only a node id was changed once the run loop had begun, the last of the
moments below, the test goes by its own one: it is known by its object from then on):
* the first test whose node id is not one of the selected tests is the error "a hook put this test into the run";
* else the first test that has the node id of a test of another group, or for whose group no place is left after those of the
  tests before it (the order of the groups can lose tests, and a group can change places inside), is the error "this test is not
  in a place of its group";
* else the tests run in the order of the list, a wave blocks the later ones when a test of it failed, a group with
  stop_on_failure=True stops at its first failure, and nothing that a hook does to a node id then changes that.

The change is made by a conftest.py in the root directory or by one in a directory below it, with all the tests, in one of these
moments: in pytest_collection_finish (tryfirst, plain or trylast), before the run loop in a wrapper of it, or in a plain
pytest_runtestloop, which comes after that of pytest-waves.  In a worker, a plain one of the root directory is never called: that of
pytest-xdist comes before it.  The hooks of a conftest.py below the root come before those of the plugins; so a tryfirst one there
would come before pytest-waves has put the tests in order, and is left out.
"""
import collections
import concurrent.futures as cf
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SRC, FIRST, COUNT = Path(sys.argv[1]).resolve(), int(sys.argv[2]), int(sys.argv[3])
JOBS = int(sys.argv[4]) if len(sys.argv) > 4 else 4
PY = os.environ.get("PY", sys.executable)
WAVES = ["setup", "main", "late"]
KINDS = ["rename", "take-id", "swap", "insert-known", "insert-copy", "insert-new", "append-new", "replace-same", "replace-all",
         "copy-all", "replace-new", "remove", "reverse", "none"]
CONFTEST = '''
import copy
import pytest

KIND, ONE, OTHER, AT, MOMENT, RENAME, WHERE, WHEN = {values!r}

def put(node, nodeid):
    """Give a node another node id."""
    if hasattr(node, "_id"):
        node._id = node._id.parse(nodeid)
    else:
        node._nodeid = nodeid

def copied(item):
    new = copy.copy(item)
    new._initrequest()  # the copy has the fixtures of the first one otherwise, with which pytest itself fails
    return new

def anew(item, name=None):
    return pytest.Function.from_parent(item.parent, name=name or item.name, callobj=item.obj)

def change(items):
    place = {{item.name: number for number, item in enumerate(items)}}
    one, other = place[ONE], place[OTHER]
    a, b = items[one], items[other]
    if KIND == "rename":
        put(a, a.nodeid + " - shown")
    elif KIND == "take-id":
        put(a, b.nodeid)
    elif KIND == "swap":
        items[one], items[other] = b, a
    elif KIND == "insert-known":
        items.insert(AT % (len(items) + 1), b)
    elif KIND == "insert-copy":
        items.insert(AT % (len(items) + 1), copied(b))
    elif KIND == "insert-new":
        items.insert(AT % (len(items) + 1), anew(b, "test_new"))
    elif KIND == "append-new":
        items.append(anew(b, "test_new"))
    elif KIND == "replace-same":
        items[one] = anew(a)
    elif KIND == "replace-all":
        items[:] = [anew(item) for item in items]
    elif KIND == "copy-all":
        items[:] = [copied(item) for item in items]
    elif KIND == "replace-new":
        items[one] = anew(a, a.name + "[late]")
    elif KIND == "remove":
        del items[one]
    elif KIND == "reverse":
        items.reverse()

@pytest.hookimpl(tryfirst=MOMENT == "first", trylast=MOMENT == "last")
def pytest_collection_finish(session):
    if MOMENT in ("first", "middle", "last"):
        change(session.items)

if MOMENT == "loop":
    @pytest.hookimpl(wrapper=True)
    def pytest_runtestloop(session):
        if session.items:
            change(session.items)
        return (yield)

if MOMENT == "plain":
    def pytest_runtestloop(session):
        if session.items:
            change(session.items)

# In hooks and not in a fixture: with pytest 9.0.0, pytest fails, or not, where a fixture changes the node id of its test.
def pytest_runtest_setup(item):
    if RENAME and WHEN == "setup":
        item._before = item.nodeid
        put(item, item.nodeid + " - shown")

@pytest.hookimpl(wrapper=True)
def pytest_runtest_teardown(item):
    result = yield
    if RENAME == "back" and hasattr(item, "_before"):  # pytest-waves skips a test before the hook above
        put(item, item._before)
    return result

if RENAME and WHEN == "protocol":
    @pytest.hookimpl(wrapper=True, tryfirst=True)
    def pytest_runtest_protocol(item):
        before = item.nodeid
        put(item, before + " - shown")
        result = yield
        if RENAME == "back":
            put(item, before)
        return result
'''


def project(seed):
    """The files, and what the model needs: the tests in their order, as (name, node id, group, wave, fails), and the change."""
    r = random.Random(seed)
    where = r.choice(("", "sub/"))
    tests, files, stops = [], {"pytest.ini": "[pytest]\nwaves =\n    " + "\n    ".join(WAVES) + "\nwaves_default = main\n"}, set()
    for number in range(r.randint(1, 4)):
        wave, stop, name = r.choice(WAVES), r.random() < 0.4, f"{where}test_m{number}.py"
        stops |= {name} if stop else set()
        lines = ["import pytest", f"pytestmark = [pytest.mark.wave({wave!r}), pytest.mark.wave_group(by='module', stop_on_failure={stop})]"]
        for _ in range(r.randint(1, 3)):
            test, fails = f"test_{len(tests)}", r.random() < 0.25
            lines += ["", f"def {test}():", f"    assert {not fails}"]
            tests.append((test, f"{name}::{test}", name, WAVES.index(wave), fails))
        files[name] = "\n".join(lines) + "\n"
    names = [test[0] for test in tests]
    what = (r.choice(KINDS), r.choice(names), r.choice(names), r.randrange(12), r.choice(("middle" if where else "first", "middle", "last", "loop", "plain")),
            r.choice(("", "", "stays", "back")), where, r.choice(("setup", "protocol")))
    files[f"{where}conftest.py"] = CONFTEST.format(values=what)
    return files, sorted(tests, key=lambda test: (test[3], test[2])), stops, what


def never(what, mode):
    """Whether nothing calls the hook that makes the change."""
    return mode == "n2" and what[4] == "plain" and not what[6]


def changed(tests, what):
    """The tests after the change, each as (node id it has, the test itself or None for a new one)."""
    kind, one, other, at = what[:4]
    place = {test[0]: number for number, test in enumerate(tests)}
    now = [(test[1], test) for test in tests]
    a, b = place[one], place[other]
    if kind == "rename":
        now[a] = (now[a][0] + " - shown", now[a][1])
    elif kind == "take-id":
        now[a] = (now[b][0], now[a][1])
    elif kind == "swap":
        now[a], now[b] = now[b], now[a]
    elif kind in ("insert-known", "insert-copy"):
        now.insert(at % (len(now) + 1), now[b])
    elif kind == "insert-new":
        now.insert(at % (len(now) + 1), (f"{now[b][1][2]}::test_new", None))
    elif kind == "append-new":
        now.append((f"{now[b][1][2]}::test_new", None))
    elif kind == "replace-new":
        now[a] = (now[a][0] + "[late]", now[a][1])
    elif kind == "remove":
        del now[a]
    elif kind == "reverse":
        now.reverse()
    return now


def model(tests, stops, what, mode):
    """("unknown" or "moved", node id), or the numbers of passed, failed and skipped tests."""
    group_of = {test[1]: test for test in tests}
    now = [(test[1], test) for test in tests] if never(what, mode) else changed(tests, what)
    if what[4] == "plain" and what[0] in ("rename", "take-id"):
        now = [(test[1], test) for _, test in now]
    for nodeid, _ in now:
        if nodeid not in group_of:
            return "unknown", nodeid
    order = iter([test[2] for test in tests])
    for nodeid, test in now:
        if group_of[nodeid][2] != test[2] or group_of[nodeid][2] not in order:
            return "moved", nodeid
    count, failed_waves, failed_groups = collections.Counter(), set(), set()
    for nodeid, test in now:
        _, _, group, wave, _ = group_of[nodeid]
        if any(failed < wave for failed in failed_waves) or group in stops and group in failed_groups:
            count["skipped"] += 1
        elif test[4]:
            count["failed"] += 1
            failed_waves.add(wave)
            failed_groups.add(group)
        else:
            count["passed"] += 1
    return "ran", dict(count)


def run(job):
    seed, mode = job
    files, tests, stops, what = project(seed)
    expected = model(tests, stops, what, mode)
    work = Path(tempfile.mkdtemp(prefix=f"hooks-{seed}-{mode}-"))
    (work / "p" / "sub").mkdir(parents=True)
    for name, text in files.items():
        (work / "p" / name).write_text(text)
    env = {k: v for k, v in os.environ.items() if k not in ("PYTEST_ADDOPTS", "CI")}
    env |= {"PYTHONDONTWRITEBYTECODE": "1", "PYTHONPATH": str(SRC), "TMPDIR": str(work), "COLUMNS": "200"}
    try:
        done = subprocess.run([PY, "-m", "pytest", "-p", "no:cacheprovider", "-q", "--tb=no", *(["-n", "2"] if mode == "n2" else [])],
                              cwd=work / "p", env=env, capture_output=True, text=True, timeout=90)
        out, code = done.stdout + done.stderr, done.returncode
    except subprocess.TimeoutExpired:
        out, code = "", "does not end"
    shutil.rmtree(work, ignore_errors=True)
    last = next((line for line in reversed(out.splitlines()) if re.search(r" in [\d.]+s", line)), "")
    count = {word.rstrip("s") if word.startswith("error") else word: int(number) for number, word in re.findall(r"(\d+) (passed|failed|skipped|errors?)", last)}
    # pytest-xdist writes its progress in front of the error
    error = re.search(r"ERROR: (.+?): (a hook put this test into the run|this test is not in a place of its group)", out)
    if error:
        got = "unknown" if error[2].startswith("a hook") else "moved", error[1]
        good = code == 4 and got == expected and not count
    else:
        got = "ran", count
        # without a test left it is 5, or 0 when the hook of the run loop took out the last one: pytest had counted it already
        good = got == expected and code in ([1] if count.get("failed") else [0] if count else [0, 5])
        if what[0] == "remove" and mode == "n2" and not (what[4] == "first" or what[4] == "middle" and what[6] or never(what, mode)):
            return job, what, None, None, None, ""  # a limit: pytest-xdist goes by the list that the worker has sent
    return job, what, good, expected, (code, *got), re.sub(r"\s+", " ", out[-300:])


def main():
    table, wrong, left = collections.Counter(), 0, 0
    jobs = [(seed, mode) for seed in range(FIRST, FIRST + COUNT) for mode in ("one", "n2")]
    with cf.ThreadPoolExecutor(JOBS) as pool:
        for (seed, mode), what, good, expected, got, tail in pool.map(run, jobs):
            if good is None:
                left += 1
                continue
            table[what[0], expected[0]] += 1
            if not good:
                wrong += 1
                print(f"{seed} {mode} {what}: expected {expected}, got {got} | {tail}", flush=True)
    for (kind, how), number in sorted(table.items()):
        print(f"{number:>5}  {kind:<13} {how}")
    print(f"{len(jobs)} runs, {left} left out, {wrong} otherwise than the model")


main()
