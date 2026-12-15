"""second.py NAME D ...: for each delay D (seconds): a narrowed part in a clone whose tree is NOT clean (an untracked
file; started with --start-anyway), in a session of its own; SIGTERM to the script alone after the control line, and
D seconds later SIGTERM (or SIGKILL with "k" after the number, as 0.3k) to its process group; then the state after the
cut-off is compared with the state before, line by line, and a state command left alive is looked for."""
import os, signal, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from common import P, PY, R, check_dirs, mine_left, remove_dirs, records_since, verdict_lines, table

name = sys.argv[1]
untracked = P / "repo" / "untracked-file.txt"
untracked.write_text("")
SCRIPT = str(P / "repo/tests/mutation_part.py")

def states(text):
    """The state blocks of a record text: label -> list of lines."""
    out, current = {}, None
    for line in text.splitlines():
        if line[20:].startswith(" state "):
            current = line[21:]; out[current] = []
        elif line.startswith("    ") and current is not None:
            out[current].append(line[4:])
        else:
            current = None
    return out

try:
    for item in sys.argv[2:]:
        kill = item.endswith("k"); delay = float(item.rstrip("k"))
        record = R / f"{name}-{item}.txt"
        size = record.stat().st_size if record.exists() else 0
        before = check_dirs(); start = time.time()
        script = subprocess.Popen([PY, SCRIPT, str(record), "--start-anyway", "--"], cwd=P / "repo",
                                  stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT,
                                  start_new_session=True, env={**os.environ, "NARROW_SLEEP": "20"})
        while not any(" ok        control" in l for l in verdict_lines(records_since(record, size))):
            time.sleep(0.05)
        time.sleep(0.5)
        os.kill(script.pid, signal.SIGTERM); sent = time.perf_counter()
        while time.perf_counter() - sent < delay:
            pass
        try:
            os.killpg(script.pid, signal.SIGKILL if kill else signal.SIGTERM)
        except ProcessLookupError:
            pass
        real = time.perf_counter() - sent
        code = script.wait()
        took = time.perf_counter() - sent
        time.sleep(1.0)
        # a command of the state that is still alive (its own group survives a signal to the script's group)
        stray = [f"{p} {v[2][:60]}" for p, v in table().items() if v[1] != "Z" and ("pip list" in v[2] or v[2].startswith("git ") or v[2].startswith("df -h"))]
        found = states(records_since(record, size))
        b = found.get("before", []); a = found.get("after the part was cut off")
        if a is None:
            print(f"D={item} (sent after {real:.3f} s): exit {code} after {took:.2f} s; NO STATE AFTER; stray commands {stray or 'none'}")
        else:
            def blocks(lines):
                keys = ("commit:", "git status", "hidden from", "python:", "python -m pip list", "variables", "niceness", "started with", "temporary directory:", "files that", "df -h", "out-of-memory", "directories", "processes")
                out, key = {}, None
                for l in lines:
                    k = next((k for k in keys if l.startswith(k)), None)
                    if k is not None:
                        key = k; out[key] = [l]
                    elif key is not None:
                        out[key].append(l)
                return out
            bb, ab = blocks(b), blocks(a)
            differ = [k for k in ("commit:", "git status", "hidden from", "python:", "python -m pip list") if bb.get(k) != ab.get(k)]
            unread = [l for l in a if "not read" in l]
            print(f"D={item} (sent after {real:.3f} s): exit {code} after {took:.2f} s; state after {len(a)} lines, before {len(b)}; "
                  f"lines that differ: {differ[:3] or 'none'}; not read: {unread or 'none'}; stray commands {stray or 'none'}")
        new = [d for d, c in check_dirs().items() if d not in before and c >= start - 1]
        left = mine_left([str(P / "repo")], new)
        for p, k in left:
            os.kill(p, signal.SIGKILL)
        if left:
            print(f"    left: {left}")
        remove_dirs(new, lambda text: None)
finally:
    untracked.unlink()
