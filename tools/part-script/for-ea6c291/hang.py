"""hang.py NAME: a narrowed part whose `git` (bin-hang/git, first on PATH) does not come back once the file hang-now
exists.  After the control line: hang-now, SIGTERM to the script alone; 5 s later what the script does; then SIGKILL to
its group, as a time limit does 1.5 s after its SIGTERM; then what is left."""
import os, signal, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from common import P, PY, R, check_dirs, mine_left, remove_dirs, records_since, verdict_lines, table

name = sys.argv[1]
record = R / f"{name}.txt"; size = record.stat().st_size if record.exists() else 0
flag = R / "hang-now"
t0 = time.time()
def say(text): print(f"[{time.time() - t0:6.2f}] {text}", flush=True)
before = check_dirs(); start = time.time()
script = subprocess.Popen([PY, str(P / "repo/tests/mutation_part.py"), str(record), "--nice", "-10", "--cores", "4-7", "--"],
                          cwd=P / "repo", stdin=subprocess.DEVNULL, stdout=open(P / "out" / f"{name}-stdout.txt", "w"),
                          stderr=subprocess.STDOUT, start_new_session=True,
                          env={**os.environ, "PATH": f"{P / 'bin-hang'}:{os.environ['PATH']}"})
try:
    while not any(" ok        control" in l for l in verdict_lines(records_since(record, size))):
        time.sleep(0.1)
    time.sleep(3)
    flag.touch()
    os.kill(script.pid, signal.SIGTERM); say("hang-now; SIGTERM to the script alone")
    time.sleep(5)
    sleepers = [(p, v[4]) for p, v in table().items() if v[2] == "sleep 611" and v[1] != "Z"]
    say(f"5 s later: the script {'is still running' if script.poll() is None else 'ended with ' + str(script.poll())}; "
        f"the hung git: {sleepers} (the group of the script is {script.pid})")
    say("the record's last lines: " + " / ".join(l[:60] for l in records_since(record, size).splitlines()[-2:]))
    os.killpg(script.pid, signal.SIGKILL); say("SIGKILL to the group of the script")
    script.wait(); time.sleep(1)
    sleepers = [(p, v[4], v[0]) for p, v in table().items() if v[2] == "sleep 611" and v[1] != "Z"]
    say(f"after the kill: the script ended with {script.returncode}; the hung git still alive (pid, group, parent): {sleepers or 'none'}")
finally:
    flag.unlink(missing_ok=True)
    for p, v in table().items():
        if v[2] == "sleep 611" and v[1] != "Z":
            os.kill(p, signal.SIGKILL); say(f"killed the hung git {p}")
    new = [d for d, c in check_dirs().items() if d not in before and c >= start - 1]
    time.sleep(0.5)
    left = mine_left([str(P / "repo")], new)
    for p, k in left:
        os.kill(p, signal.SIGKILL)
    say(f"left of the part: {left or 'none'}")
    remove_dirs(new, say)
