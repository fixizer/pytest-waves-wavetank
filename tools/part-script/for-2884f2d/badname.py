"""badname.py NAME ACTION: a narrowed part; after the control line a process is started whose name in /proc/PID/stat is
cut in the middle of a UTF-8 character (the script bin/run_테스트실행기.sh); then ACTION: term-script (SIGTERM to the script
alone), term-group, or end (let the part end by itself); every 0.1 s what lives of the part is noted."""
import os, signal, subprocess, sys, time
from pathlib import Path
SP = Path("$SP")
P = SP / "r288/P"; R = Path("/root/pytest-waves-review-records/r288"); PY = str(SP / "x39/venv/bin/python")
name, action = sys.argv[1], sys.argv[2]
record = R / f"{name}.txt"; out = P / "out" / f"{name}-stdout.txt"
t0 = time.time()
def say(text): print(f"[{time.time() - t0:6.2f}] {text}", flush=True)
def table():
    found = {}
    for d in os.listdir("/proc"):
        if d.isdigit():
            try:
                with open(f"/proc/{d}/stat", "rb") as f: fields = f.read().rsplit(b")", 1)[1].split()
                with open(f"/proc/{d}/cmdline", "rb") as f: cmd = f.read().decode(errors="replace").replace("\0", " ")
                with open(f"/proc/{d}/environ", "rb") as f: env = f.read().split(b"\0")
                tmp = next((v[7:].decode(errors="replace") for v in env if v.startswith(b"TMPDIR=")), "")
                found[int(d)] = (int(fields[1]), fields[0].decode(), cmd, tmp)
            except (OSError, IndexError, ValueError):
                pass
    return found
def kind(c):
    return "CHECK" if "mutation_check.py" in c else "RUN" if "-m pytest" in c else "WORKER" if "stdin.readline" in c else "SCRIPT" if "mutation_part.py" in c else "?"
def part(found):
    result = {}
    for p, (parent, state, cmd, tmp) in found.items():
        if p == script.pid or "repo/tests/mutation_check.py" in cmd and "badname" not in cmd or (tmp and (Path(tmp).parent / "control").is_dir()):
            result[p] = f"{kind(cmd)}{' zombie' if state == 'Z' else ''} (parent {parent})"
    return result
script = subprocess.Popen([PY, str(P / "repo/tests/mutation_part.py"), str(record), "--nice", "-10", "--cores", "4-7", "--"],
                          stdin=subprocess.DEVNULL, stdout=open(out, "w"), stderr=subprocess.STDOUT, start_new_session=True)
say(f"the script is {script.pid}")
while " ok        control" not in (record.read_text(errors="replace") if record.exists() else ""):
    time.sleep(0.1)
time.sleep(4)
bad = subprocess.Popen([str(P / "bin/run_테스트실행기.sh"), "300"], start_new_session=True)
time.sleep(0.3)
say(f"started the process with the cut name, pid {bad.pid}: {Path(f'/proc/{bad.pid}/stat').read_bytes().split(b')')[0][:40]!r}")
say(f"the part now: {part(table())}")
if action == "term-script":
    os.kill(script.pid, signal.SIGTERM); say("SIGTERM to the script alone")
elif action == "term-group":
    os.killpg(script.pid, signal.SIGTERM); say("SIGTERM to the group of the script")
last = None; end = time.time() + (60 if action != "end" else 120)
while time.time() < end:
    now = part(table())
    code = script.poll()
    text = f"script {'running' if code is None else 'ended with ' + str(code)}; " + (", ".join(f"{p} {v}" for p, v in sorted(now.items()) if p != script.pid) or "nothing else of the part")
    if text != last:
        say(text); last = text
    if code is not None and len([p for p in now if p != script.pid]) == 0:
        break
    time.sleep(0.1)
say("the record after the control line:")
lines = record.read_text(errors="replace").splitlines()
start = max(i for i, l in enumerate(lines) if " ok        control" in l)
for l in lines[start:]:
    if " sample: " not in l: print("        " + l[:200])
say("the end of the script's output:")
for l in out.read_text(errors="replace").splitlines()[-3:]: print("        " + l[:200])
os.killpg(bad.pid, signal.SIGKILL); bad.wait()
say(f"the --state form now that the process is gone: exit code {subprocess.run([PY, str(P / 'repo/tests/mutation_part.py'), str(record), '--state', 'after the part was cut off'], capture_output=True).returncode}")
lines = record.read_text(errors="replace").splitlines()
for l in lines[max(i for i, l in enumerate(lines) if "state after the part was cut off" in l):]:
    if l.startswith(("    directories", "    processes")) or l.strip()[:1].isdigit(): print("        " + l[:200])
