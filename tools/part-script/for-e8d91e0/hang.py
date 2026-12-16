"""hang.py NAME MODE: a narrowed part of my clone whose PATH starts with a stand-in of git.

MODE term     bin-hang: after the line of the control, hang-now, then SIGTERM to the script alone; follow it to its end
     killgrp  bin-hang: after the line of the control, hang-now, SIGTERM to the script alone, 5 s later SIGKILL to its
              group (as a time limit does): what is left of the hung git
     before   bin-hang: hang-now before the start: the state before hangs; how long until the start is refused
     escape   bin-escape: escape-now before the start: a git that leaves a process of another session holding its
              pipes; follow the start for up to 200 s
     nosetpriv  a PATH with git and df but no setpriv: the start is refused with that reason
The script runs in a session of its own (its own group), its output to out/NAME-stdout.txt."""
import os, signal, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from common import P, PY, R, check_dirs, mine_left, remove_dirs, records_since, verdict_lines, table, show_run, wait_for_no_mine_running

name, mode = sys.argv[1], sys.argv[2]
record = R / f"{name}.txt"; size = record.stat().st_size if record.exists() else 0
t0 = time.time()
def say(text): print(f"[{time.time() - t0:7.2f}] {text}", flush=True)
wait_for_no_mine_running(say)
hang = R / "hang-now"; escape = R / "escape-now"
path = os.environ["PATH"]
if mode in ("term", "killgrp", "before"):
    path = f"{P / 'bin-hang'}:{path}"
elif mode == "escape":
    path = f"{P / 'bin-escape'}:{path}"
elif mode == "nosetpriv":
    nos = P / "bin-nosetpriv"; nos.mkdir(exist_ok=True)
    for tool in ("git", "df", "sleep", "bash", "env"):
        if not (nos / tool).exists():
            (nos / tool).symlink_to(f"/usr/bin/{tool}")
    path = str(nos)
if mode == "before":
    hang.touch()
if mode == "escape":
    escape.touch()
before = check_dirs(); start = time.time()
out = open(P / "out" / f"{name}-stdout.txt", "w")
script = subprocess.Popen([PY, str(P / "repo/tests/mutation_part.py"), str(record), "--nice", "-10", "--cores", "4-7", "--"],
                          cwd=P / "repo", stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.STDOUT,
                          start_new_session=True, env={**os.environ, "PATH": path})
def sleepers():
    return [(p, v[2], v[4], v[5], v[0]) for p, v in table().items() if v[2].startswith("sleep 61") and v[1] != "Z"]
try:
    if mode in ("term", "killgrp"):
        while not any(" ok        control" in l for l in verdict_lines(records_since(record, size))):
            if script.poll() is not None:
                raise SystemExit(f"ended before the control: {script.returncode}")
            time.sleep(0.1)
        time.sleep(3)
        hang.touch()
        os.kill(script.pid, signal.SIGTERM); say("hang-now; SIGTERM to the script alone")
        if mode == "killgrp":
            time.sleep(5)
            say(f"5 s later: the script {'is still running' if script.poll() is None else 'ended with ' + str(script.poll())}; "
                f"hung git (pid, command, group, session, parent): {sleepers()}")
            os.killpg(script.pid, signal.SIGKILL); say("SIGKILL to the group of the script")
            script.wait(); time.sleep(1)
            say(f"after the kill: the script ended with {script.returncode}; hung git still alive: {sleepers() or 'none'}")
        else:
            last = None
            while script.poll() is None and time.time() - t0 < 400:
                now = sleepers()
                if now != last:
                    say(f"hung git now: {now or 'none'}"); last = now
                time.sleep(1)
            say(f"the script ended with {script.poll()} after {time.time() - t0:.1f} s; hung git: {sleepers() or 'none'}")
    else:
        limit = 230 if mode in ("before", "escape") else 60
        last = None
        while script.poll() is None and time.time() - t0 < limit:
            now = sleepers()
            if now != last:
                say(f"sleepers now: {now or 'none'}"); last = now
            time.sleep(1)
        say(f"the script: {'STILL RUNNING' if script.poll() is None else 'ended with ' + str(script.poll())} after "
            f"{time.time() - t0:.1f} s; sleepers {sleepers() or 'none'}")
        if script.poll() is None:
            stack = Path(f"/proc/{script.pid}/task/{script.pid}/syscall").read_text().split()[0]
            say(f"the main thread of the script is in system call {stack} (63 = read, 73 = ppoll on aarch64)")
            os.killpg(script.pid, signal.SIGKILL); script.wait(); say("killed the group of the script")
finally:
    hang.unlink(missing_ok=True); escape.unlink(missing_ok=True)
    for p, *_ in sleepers():
        os.kill(p, signal.SIGKILL); say(f"killed the stand-in sleep {p}")
    time.sleep(0.5)
    new = [d for d, c in check_dirs().items() if d not in before and c >= start - 1]
    left = mine_left([str(P / "repo")], new)
    for p, k in left:
        try:
            os.kill(p, signal.SIGKILL)
        except OSError:
            pass
    say(f"left of the part: {left or 'none'}; my check directories: {new or 'none'}")
    remove_dirs(new, say)
    say("this run's lines:")
    show_run(records_since(record, size), say)
    say("output: " + (P / "out" / f"{name}-stdout.txt").read_text(errors="replace")[-600:].replace("\n", " / "))
