"""run.py NAME [--cwd DIR] [--env K=V] ... [--stdout FILE|-] -- WORDS...: run WORDS (a command line, PY for the Python of
x39, RECORD for the record R/NAME.txt) in a session of its own with cwd DIR (default my clone), its output to out/NAME-stdout.txt
(or FILE), and then the exit code, this run's lines of the record, what is left, and the removal of my check's
directory."""
import os, signal, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from common import P, PY, R, check_dirs, mine_left, remove_dirs, records_since, show_run, wait_for_no_mine_running

args = sys.argv[1:]
name = args.pop(0)
cwd = P / "repo"; env = dict(os.environ); stdout = P / "out" / f"{name}-stdout.txt"
while args and args[0] != "--":
    option = args.pop(0)
    if option == "--cwd":
        cwd = Path(args.pop(0))
    elif option == "--env":
        key, _, value = args.pop(0).partition("=")
        env[key] = value
    elif option == "--stdout":
        stdout = args.pop(0)
words = [PY if w == "PY" else str(R / f"{name}.txt") if w == "RECORD" else w for w in args[1:]]
record = R / f"{name}.txt"
wait_for_no_mine_running()
size_before = record.stat().st_size if record.exists() else 0
dirs_before = check_dirs()
start = time.time()
out = subprocess.DEVNULL if stdout == "-" else open(stdout, "w")
done = subprocess.run(words, cwd=cwd, stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.STDOUT, env=env,
                      start_new_session=True)
print(f"exit code {done.returncode} after {time.time() - start:.2f} s")
print("-- this run's lines of the record (samples left out; states: their key lines):")
show_run(records_since(record, size_before))
time.sleep(0.5)
new = [d for d, c in check_dirs().items() if d not in dirs_before and c >= start - 1]
left = mine_left([str(P / "repo"), str(cwd)], new)
print(f"-- left: processes {left or 'none'}; my check directories {new or 'none'}")
for p, k in left:
    try:
        os.kill(p, signal.SIGKILL)
    except OSError:
        pass
remove_dirs(new)
