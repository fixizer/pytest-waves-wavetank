"""breaches.py SRC [--base FILE] [--part I/N] [--jobs J] [--all] [WORD ...]: break one rule of the trial at a time (changes.py) and
tell which cases of ../cases.py notice it.

SRC is src/ of bb9cd80 with ../repair.patch.  The baseline, all cases with the unchanged SRC, runs twice, and a case that does not
end the same way twice is left out; with --base it is kept in FILE and read from there the next time.  For each change the cases
run until two of them end otherwise (all of them with --all), and each of these a second time, so that chance names none.  A change
that no case notices is "NOT NOTICED".  WORD: only the changes with it in their names.  PY, PLUGPY and SCHEMPY as in ../cases.py.
"""
import concurrent.futures as cf
import json
import os
import re
import shutil
import sys
import tempfile
import threading
import time
from pathlib import Path

REVIEW = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from changes import BREACHES  # noqa: E402

args = sys.argv[1:]
options = {"--part": "1/1", "--jobs": "4", "--base": ""}
for flag in options:
    if flag in args:
        at = args.index(flag)
        options[flag] = args[at + 1]
        del args[at:at + 2]
EVERY = "--all" in args
args = [a for a in args if a != "--all"]
SRC, WORDS = Path(args[0]).resolve(), args[1:]
TMP = Path(tempfile.mkdtemp(prefix="breaches-"))
os.environ |= {"CASES_TMP": str(TMP / "cases"), "LIMIT": os.environ.get("LIMIT", "40"), "LOGS": "1", "WIDTH": "160"}
Path(os.environ["CASES_TMP"]).mkdir(parents=True)
text = (REVIEW / "cases.py").read_text()
assert text.rstrip().endswith("\nmain()")
space = {"__file__": str(REVIEW / "cases.py"), "__name__": "cases"}
exec(compile(text.rstrip()[: -len("main()")], str(REVIEW / "cases.py"), "exec"), space)
CASES, run, ways = space["CASES"], space["run"], space["ways"]
# In these two orders of events are possible with -n.
RACES = {"gone-after", "gone-after-no-waves", "outside-worker"}
NAMES = [name for name in CASES if name not in RACES]


def seen(src, name, mode):
    """What a case gives, without what chance decides with -n: which worker ran a test, and the order of the workers' lines."""
    exit_, summary, bodies, error, logs = run(("base", src, name, mode))[1:]
    return [str(exit_), summary, str(sorted(re.sub(r"gw\d+", "gw", body) for body in bodies)), error, str(logs if mode == "one" else sorted(logs))]


def results(src, stop):
    jobs = [(name, mode) for name in NAMES for mode in ways(name)]
    found, lock = {}, threading.Lock()

    def one(job):
        if stop is not None and stop(found):
            return
        got = seen(src, *job)
        with lock:
            found[job] = got

    with cf.ThreadPoolExecutor(int(options["--jobs"])) as pool:
        list(pool.map(one, jobs))
    return found


def baseline():
    kept = Path(options["--base"]) if options["--base"] else None
    if kept is not None and kept.exists():
        return {tuple(key): value for key, value in json.loads(kept.read_text())}
    first, second = results(str(SRC), None), results(str(SRC), None)
    shaky = [key for key in first if first[key] != second[key]]
    print("not the same twice, left out:", *([" ".join(key) for key in shaky] or ["none"]), flush=True)
    base = {key: value for key, value in first.items() if key not in shaky}
    if kept is not None:
        kept.write_text(json.dumps([[list(key), value] for key, value in base.items()]))
    return base


def main():
    began = time.time()
    base = baseline()
    print(f"baseline: {len(base)} runs, {time.time() - began:.0f} s", flush=True)
    part, parts = map(int, options["--part"].split("/"))
    chosen = [change for change in BREACHES if not WORDS or any(word in change[0] for word in WORDS)]
    for name, file, old, new in chosen[part - 1:: parts]:
        src = TMP / name / "src"
        shutil.copytree(SRC, src)
        target = src / "pytest_waves" / file
        body = target.read_text()
        if body.count(old) != 1:
            print(f"{name:<34} APPLIES {body.count(old)} TIMES", flush=True)
            continue
        target.write_text(body.replace(old, new))
        compile(target.read_text(), str(target), "exec")

        def differs(found):
            return [key for key in list(found) if key in base and found[key] != base[key]]

        began = time.time()
        found = results(str(src), None if EVERY else lambda so_far: len(differs(so_far)) >= 2)
        bad = differs(found)
        again = [key for key in bad if seen(str(src), *key) != base[key]]
        shown = "; ".join(f"{key[0]} {key[1]}: {base[key][0]} {base[key][1]} -> {found[key][0]} {found[key][1]}" for key in again[:None if EVERY else 2])
        print(f"{name:<34} {'noticed' if again else 'NOT NOTICED'} ({len(again)} of {len(bad)}) {time.time() - began:4.0f} s  {shown}", flush=True)
        shutil.rmtree(src, ignore_errors=True)


try:
    main()
finally:
    shutil.rmtree(TMP, ignore_errors=True)
