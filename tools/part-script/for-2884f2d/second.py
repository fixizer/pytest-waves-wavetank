"""second.py NAME D ...: for each delay D (seconds): a narrowed part in a clone whose tree is NOT clean (started with
--start-anyway); SIGTERM to the script alone, and D seconds later SIGTERM to its process group; then what the state after
the cut-off says about the commit, git status and pip list."""
import os, shutil, signal, subprocess, sys, time
from pathlib import Path
SP = Path("$SP")
P = SP / "r288/P"; R = Path("/root/pytest-waves-review-records/r288"); PY = str(SP / "x39/venv/bin/python")
name = sys.argv[1]
(P / "repo" / "untracked-file.txt").write_text("")
try:
    for delay in map(float, sys.argv[2:]):
        record = R / f"{name}-{delay:.3f}.txt"
        script = subprocess.Popen([PY, str(P / "repo/tests/mutation_part.py"), str(record), "--start-anyway", "--"],
                                  stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT, start_new_session=True,
                                  env={**os.environ, "NARROW_TESTS": "tests/test_registration.py", "NARROW_ENTRIES": "4", "NARROW_SLEEP": "20"})
        while " ok        control" not in (record.read_text(errors="replace") if record.exists() else ""): time.sleep(0.05)
        time.sleep(0.5)
        os.kill(script.pid, signal.SIGTERM); sent = time.perf_counter()
        while time.perf_counter() - sent < delay: pass
        try: os.killpg(script.pid, signal.SIGTERM)
        except ProcessLookupError: pass
        real = time.perf_counter() - sent
        script.wait()
        lines = record.read_text(errors="replace").splitlines()
        at = max((i for i, l in enumerate(lines) if "state after the part was cut off" in l), default=None)
        if at is None:
            print(f"D={delay:.3f} (sent after {real:.3f} s): exit {script.returncode}; no state after the cut-off"); continue
        state = lines[at:]
        commit = next(l for l in state if l.startswith("    commit:"))[4:30]
        status = next(l for l in state if l.startswith("    git status"))[4:]
        pip = sum(1 for l in state[state.index("    python -m pip list:") + 1:] if l.strip() and not l.startswith("    variables")) if "    python -m pip list:" in state else -1
        pip = 0
        counting = False
        for l in state:
            if l == "    python -m pip list:": counting = True; continue
            if l.startswith("    variables"): break
            if counting and l.strip(): pip += 1
        df = sum(1 for l in state if l.startswith("    tmpfs") or l.startswith("    Filesystem"))
        print(f"D={delay:.3f} (sent after {real:.3f} s): exit {script.returncode}; {commit!r}; {status.split(': ', 1)[1]!r}; lines of pip list: {pip}; lines of df: {df}")
        for d in Path("/tmp").glob("tmp*/control"):
            shutil.rmtree(d.parent, ignore_errors=True)
finally:
    (P / "repo" / "untracked-file.txt").unlink()
