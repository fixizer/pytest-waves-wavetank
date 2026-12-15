"""namers.py NAME: (k) processes that only name one of the two files, and Pythons that run such a file in another way;
a --state form and a start beside them; then, while that part runs (started under timeout, nice and taskset), a second
part (refused) and a --state form on another record, whose list of processes is shown."""
import os, signal, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from common import P, PY, R, check_dirs, mine_left, remove_dirs, records_since, verdict_lines, table

name = sys.argv[1]
clone = P / "repo"
SCRIPT = str(clone / "tests/mutation_part.py")
t0 = time.time()
def say(text): print(f"[{time.time() - t0:6.2f}] {text}", flush=True)
elsewhere = P / "elsewhere"; elsewhere.mkdir(exist_ok=True)
(elsewhere / "mutation_check.py").write_text("import time\ntime.sleep(40)\n")
namers = [
    ["tail", "-f", "tests/mutation_check.py"],
    ["timeout", "60", "tail", "-f", "tests/mutation_part.py"],
    ["bash", "-c", "exec -a vim tail -f tests/mutation_check.py"],
    ["bash", "-c", "exec -a git tail -f /dev/null ':!tests/mutation_part.py' 2>/dev/null"],
    ["tail", "-f", str(elsewhere / "mutation_check.py")],
    ["bash", "-c", "sleep 40; : tests/mutation_check.py"],
    [PY, "-c", "import time; time.sleep(40)", "tests/mutation_check.py"],
    [PY, "-m", "this_module_does_not_exist_x", "tests/mutation_part.py"],
    [PY, "-W", "ignore", "-c", "import time; time.sleep(40)", "tests/mutation_part.py"],
    [PY, str(elsewhere / "mutation_check.py")],
]
procs = []
for command in namers:
    procs.append(subprocess.Popen(command, cwd=clone, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                  stderr=subprocess.DEVNULL, start_new_session=True))
time.sleep(1)
found = table()
for p in procs:
    try:
        say(f"  namer {p.pid}: {found[p.pid][2][:110] if p.pid in found else 'ended: ' + str(p.poll())}")
    except KeyError:
        pass
try:
    rec = R / f"{name}-state.txt"; size = rec.stat().st_size if rec.exists() else 0
    done = subprocess.run([PY, SCRIPT, str(rec), "--state", "beside processes that name the files"], cwd=clone, capture_output=True, text=True)
    listed = [l for l in records_since(rec, size).splitlines() if l.startswith("    processes") or (l.strip().split() or ["x"])[0].isdigit()]
    say(f"(k1) the --state form: exit {done.returncode}; {listed}")
    told = procs.pop()  # the Python that runs a file named mutation_check.py elsewhere: told by design; ended before k2
    os.killpg(told.pid, signal.SIGKILL); told.wait(); say(f"ended {told.pid}, the Python that runs elsewhere/mutation_check.py")
    rec = R / f"{name}-start.txt"; size = rec.stat().st_size if rec.exists() else 0
    before = check_dirs(); start = time.time()
    first = subprocess.Popen(["timeout", "300", "nice", "-n", "1", "taskset", "-c", "4-7", PY, SCRIPT, str(rec), "--nice", "-10", "--cores", "4-7", "--"],
                             cwd=clone, stdin=subprocess.DEVNULL, stdout=open(P / "out" / f"{name}-start-stdout.txt", "w"),
                             stderr=subprocess.STDOUT, start_new_session=True)
    while not any(" ok        control" in l for l in verdict_lines(records_since(rec, size))):
        if first.poll() is not None:
            say(f"(k2) the start beside them ended early: {first.returncode}: " + " / ".join(l[21:120] for l in records_since(rec, size).splitlines() if "refused" in l))
            break
        time.sleep(0.2)
    else:
        say("(k2) the start beside them was not refused: its control line is in the record (started under timeout, nice, taskset)")
        for l in records_since(rec, size).splitlines():
            if l.startswith("    processes") or (l.strip().split() or ["x"])[0].isdigit():
                say("     its state before: " + l[:150])
        rec2 = R / f"{name}-second.txt"; size2 = rec2.stat().st_size if rec2.exists() else 0
        done = subprocess.run([PY, SCRIPT, str(rec2), "--nice", "-10", "--cores", "4-7", "--"], cwd=clone, capture_output=True, text=True)
        say(f"(k3) a second part beside it: exit {done.returncode}: " + " / ".join(l[21:260] for l in records_since(rec2, size2).splitlines() if "refused" in l))
        rec3 = R / f"{name}-state-beside.txt"; size3 = rec3.stat().st_size if rec3.exists() else 0
        subprocess.run([PY, SCRIPT, str(rec3), "--state", "beside a part under timeout, nice and taskset"], cwd=clone, capture_output=True)
        found = table()
        for l in records_since(rec3, size3).splitlines():
            if (l.strip().split() or ["x"])[0].isdigit():
                pid = int(l.split()[0])
                say(f"     listed: {l[4:130]}  (parent {found.get(pid, ('?',))[0]})")
        chain = []
        p = first.pid
        say(f"     the timeout process {first.pid} is {'listed' if any(l.split()[0] == str(first.pid) for l in records_since(rec3, size3).splitlines() if (l.strip().split() or ['x'])[0].isdigit()) else 'not listed'}")
        first.wait(timeout=300)
        say(f"(k2) the part ended with {first.returncode}")
    new = [d for d, c in check_dirs().items() if d not in before and c >= start - 1]
    remove_dirs([d for d in new if Path(d).exists()], say)
finally:
    for p in procs:
        try:
            os.killpg(p.pid, signal.SIGKILL)
        except OSError:
            pass
        p.wait()
    say(f"left of mine: {mine_left([str(clone)], []) or 'none'}")
