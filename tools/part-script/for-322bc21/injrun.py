"""injrun.py NAME POINT [SIGNAL] [--state LABEL | -- ARGUMENT ...]: inject.py in a session of its own; then the exit
code, this run's lines of the record, what is left (processes of my clone, of my check directories, and the
stand-ins), and the removal of my check's directory (one that appeared after the start).

With HELPER=1 in the environment it runs instead `python -B docs/design/part_trials.py inject POINT RECORD ARGUMENT ...`
of my clone (the helper's own injection), for the points that the helper has."""
import os, signal, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from common import P, PY, R, check_dirs, mine_left, remove_dirs, records_since, show_run, wait_for_no_mine_running, table

name = sys.argv[1]
record = R / f"{name}.txt"
wait_for_no_mine_running()
size_before = record.stat().st_size if record.exists() else 0
dirs_before = check_dirs()
start = time.time()
if os.environ.get("HELPER") == "1":
    point = sys.argv[2]
    rest = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    command = [PY, "-B", "docs/design/part_trials.py", "inject", point, str(record), *rest]
else:
    command = [PY, "-B", str(P / "tools/inject.py"), *sys.argv[1:]]
with open(P / "out" / f"{name}-stdout.txt", "w") as out:
    CLONE = os.environ.get("CLONE", "repo")
    done = subprocess.run(command, cwd=P / CLONE, stdout=out, stderr=subprocess.STDOUT, start_new_session=True)
print(f"exit code {done.returncode} after {time.time() - start:.2f} s")
for line in (P / "out" / f"{name}-stdout.txt").read_text(errors="replace").splitlines():
    if any(word in line for word in ("INJECT", "WATCHDOG", "Traceback", "Error", "main() returned", "failed", "signal")):
        print("    out: " + line[:250])
print("-- this run's lines of the record (samples left out; states: their key lines):")
show_run(records_since(record, size_before))
time.sleep(0.5)
new = [d for d, c in check_dirs().items() if d not in dirs_before and c >= start - 1]
left = mine_left([str(P / os.environ.get("CLONE", "repo"))], new, extra=("part_trials.py standin",))
print(f"-- left: processes {left or 'none'}; my check directories {new or 'none'}")
for p, k in left:
    try:
        os.kill(p, signal.SIGKILL)
    except OSError:
        pass
remove_dirs(new)
