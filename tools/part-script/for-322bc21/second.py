"""second.py NAME DELAY...: for each delay, a narrowed part in a session of its own; after its control line SIGTERM to
the script alone, then DELAY s later SIGTERM to its whole group: the state after has to be whole (its last key there)."""
import os, signal, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from common import P, PY, R, check_dirs, mine_left, remove_dirs, records_since, verdict_lines, wait_for_no_mine_running

name = sys.argv[1]
for delay in map(float, sys.argv[2:]):
    wait_for_no_mine_running()
    record = R / f"{name}-{delay}.txt"
    size = record.stat().st_size if record.exists() else 0
    before = check_dirs(); start = time.time()
    p = subprocess.Popen([PY, "tests/mutation_part.py", str(record), "--nice", "-10", "--cores", "4-7", "--"],
                         cwd=P / "repo", stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                         start_new_session=True)
    while not any(" ok        control" in l for l in verdict_lines(records_since(record, size))) and p.poll() is None:
        time.sleep(0.1)
    time.sleep(1)
    os.kill(p.pid, signal.SIGTERM)
    time.sleep(delay)
    try:
        os.killpg(p.pid, signal.SIGTERM)
    except ProcessLookupError:
        pass
    code = p.wait()
    text = records_since(record, size)
    state = text[text.find("state after the part was cut off"):]
    keys = [l.split(":")[0].strip() for l in state.splitlines() if l.startswith("    ") and not l.startswith("     ")]
    unread = [l.strip()[:120] for l in state.splitlines() if "not read" in l]
    print(f"  delay {delay}: exit {code}; cut off lines {text.count('cut off by signal')}; state after keys "
          f"{len(keys)}, last {keys[-1] if keys else None!r}; not read: {unread or 'none'}", flush=True)
    time.sleep(0.5)
    new = [d for d, c in check_dirs().items() if d not in before and c >= start - 1]
    left = mine_left([str(P / "repo")], new)
    for pid, k in left:
        os.kill(pid, signal.SIGKILL)
    if left:
        print(f"    left: {left}")
    remove_dirs(new, lambda s: None)
