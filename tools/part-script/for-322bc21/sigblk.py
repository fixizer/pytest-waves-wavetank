"""sigblk.py NAME -- COMMAND ...: run COMMAND (words; PY = the Python of x39, RECORD = R/NAME.txt) in a session of its
own with bin-sigblk first on the PATH (git and df write the mask with which they started), and poll /proc every 10 ms
for the processes below it, writing the mask of blocked signals of each (SigBlk of its main thread) once.  Then the
exit code, the record's lines and what is left.  SIGHUP, SIGINT and SIGTERM are bits 0, 1 and 14 (0x4003)."""
import os, signal, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from common import P, PY, R, check_dirs, mine_left, remove_dirs, records_since, show_run, below, table, kind, wait_for_no_mine_running

args = sys.argv[1:]
name = args.pop(0)
cwd = P / os.environ.get("CLONE", "repo")
words = [PY if w == "PY" else str(R / f"{name}.txt") if w == "RECORD" else w for w in args[args.index("--") + 1:]]
record = R / f"{name}.txt"
log = R / "sigblk.log"
wait_for_no_mine_running()
size_before = record.stat().st_size if record.exists() else 0
log_before = log.stat().st_size if log.exists() else 0
dirs_before = check_dirs()
start = time.time()
env = {**os.environ, "PATH": f"{P / 'bin-sigblk'}:{os.environ['PATH']}"}
out = open(P / "out" / f"{name}-stdout.txt", "w")
p = subprocess.Popen(words, cwd=cwd, stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.STDOUT, env=env,
                     start_new_session=True)
seen = {}
def status(pid):
    try:
        with open(f"/proc/{pid}/status") as f:
            fields = dict(line.rstrip("\n").split(":\t", 1) for line in f if ":\t" in line)
        return fields.get("SigBlk", "?")
    except OSError:
        return None
while p.poll() is None:
    found = table()
    for pid in below(p.pid, found):
        if pid not in seen and pid in found:
            blk = status(pid)
            if blk is not None:
                seen[pid] = (kind(found[pid][2]), found[pid][2][:90], blk)
    time.sleep(0.01)
print(f"exit code {p.returncode} after {time.time() - start:.2f} s")
masks = {}
for pid, (k, cmd, blk) in sorted(seen.items()):
    masks.setdefault((k if not k.startswith("other") else "other", blk), []).append(cmd)
for (k, blk), cmds in sorted(masks.items()):
    print(f"  polled {len(cmds):3d} x {k:8s} SigBlk {blk}  e.g. {cmds[0][:80]}")
lines = log.read_text()[log_before:].splitlines() if log.exists() else []
counted = {}
for line in lines:
    words_ = line.split()
    counted.setdefault((words_[0], words_[6]), 0)
    counted[(words_[0], words_[6])] += 1
for (tool, blk), n in sorted(counted.items()):
    print(f"  stand-in {tool}: {n} started with SigBlk {blk}")
bad = [k for k in list(masks) if int(k[1], 16) & 0x4003] + [k for k in counted if int(k[1], 16) & 0x4003]
print(f"  started with SIGHUP, SIGINT or SIGTERM blocked: {bad or 'none'}")
print("-- this run's lines of the record (samples left out; states: their key lines):")
show_run(records_since(record, size_before))
time.sleep(0.5)
new = [d for d, c in check_dirs().items() if d not in dirs_before and c >= start - 1]
left = mine_left([str(cwd)], new, extra=("part_trials.py standin",))
print(f"-- left: processes {left or 'none'}; my check directories {new or 'none'}")
for pid, k in left:
    try:
        os.kill(pid, signal.SIGKILL)
    except OSError:
        pass
remove_dirs(new)
