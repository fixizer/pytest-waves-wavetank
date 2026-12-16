"""wdog.py NAME: the helper's `inject stateafter` with a git that hangs in the state after (bin-hang, hang-now set after
the line of the control): the signal is noted, the state after hangs three limits (180 s), so the helper's watchdog has
to end it 120 s after the moment: exit code 5 and RECORD.stacks."""
import os, signal, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from common import P, PY, R, check_dirs, mine_left, remove_dirs, records_since, verdict_lines, table, show_run, wait_for_no_mine_running

name = sys.argv[1]
record = R / f"{name}.txt"; stacks = Path(f"{record}.stacks")
wait_for_no_mine_running()
size = record.stat().st_size if record.exists() else 0
hang = R / "hang-now"
t0 = time.time()
def say(text): print(f"[{time.time() - t0:7.2f}] {text}", flush=True)
before = check_dirs()
out = open(P / "out" / f"{name}-stdout.txt", "w")
p = subprocess.Popen([PY, "-B", "docs/design/part_trials.py", "inject", "stateafter", str(record)], cwd=P / "repo",
                     stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.STDOUT, start_new_session=True,
                     env={**os.environ, "PATH": f"{P / 'bin-hang'}:{os.environ['PATH']}"})
try:
    while not any(" ok        control" in l for l in verdict_lines(records_since(record, size))) and p.poll() is None:
        time.sleep(0.2)
    hang.touch(); say("hang-now after the line of the control")
    code = p.wait(timeout=400)
    say(f"the helper ended with exit code {code}; RECORD.stacks: {stacks.exists()} "
        f"({stacks.stat().st_size if stacks.exists() else 0} bytes)")
finally:
    hang.unlink(missing_ok=True)
    for pid, v in table().items():
        if v[2].startswith("sleep 611") and v[1] != "Z":
            os.kill(pid, signal.SIGKILL); say(f"killed a hung git {pid} (left)")
    time.sleep(0.5)
    new = [d for d, c in check_dirs().items() if d not in before and c >= t0 - 1]
    left = mine_left([str(P / "repo")], new)
    for pid, k in left:
        os.kill(pid, signal.SIGKILL)
    say(f"left: {left or 'none'}; my check directories {new or 'none'}")
    remove_dirs(new, say)
show_run(records_since(record, size), say, 200)
for line in (P / "out" / f"{name}-stdout.txt").read_text(errors="replace").splitlines():
    if "INJECT" in line or "WATCHDOG" in line:
        say("out: " + line[:200])
if stacks.exists():
    say("stacks: " + " / ".join(l.strip() for l in stacks.read_text().splitlines() if "File" in l)[:600])
