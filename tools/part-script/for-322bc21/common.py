"""Shared helpers of my trial tools for tests/mutation_part.py at e8d91e0 (record form 4)."""
import os, signal, shutil, subprocess, time
from pathlib import Path

SP = Path("$SP")
P = SP / "r32/P"
REPO = P / "repo"
PY = str(SP / "x39/venv/bin/python")
R = Path("/root/pytest-waves-review-records/r32")
VERDICTS = ("ok", "FAILED", "killed", "SURVIVED", "STALE", "BROKEN")
FLAG = SP / "r32/mine.running"


def table():
    """pid -> (parent, state, command line, TMPDIR, process group, session)."""
    found = {}
    for d in os.listdir("/proc"):
        if d.isdigit():
            try:
                with open(f"/proc/{d}/stat", "rb") as f:
                    fields = f.read().rsplit(b")", 1)[1].split()
                with open(f"/proc/{d}/cmdline", "rb") as f:
                    cmd = f.read().decode(errors="replace").replace("\0", " ").strip()
                with open(f"/proc/{d}/environ", "rb") as f:
                    env = f.read().split(b"\0")
            except (OSError, IndexError, ValueError):
                continue
            tmp = next((v[7:].decode(errors="replace") for v in env if v.startswith(b"TMPDIR=")), "")
            found[int(d)] = (int(fields[1]), fields[0].decode(errors="replace"), cmd, tmp, int(fields[2]), int(fields[3]))
    return found


def below(pid, found):
    result, grew = {pid}, True
    while grew:
        more = {c for c, v in found.items() if v[0] in result} - result
        result |= more
        grew = bool(more)
    return result


def kind(command):
    if "mutation_part.py" in command:
        return "SCRIPT"
    if "mutation_check.py" in command:
        return "CHECK"
    if "-m pytest" in command:
        return "RUN"
    if "sys.stdin.readline" in command:
        return "WORKER"
    if "part_trials.py" in command:
        return "HELPER"
    if not command:
        return "(no command line)"
    return "other: " + command[-70:]


def check_dirs():
    """The directories with control/ in /tmp and /var/tmp now, with their change times."""
    out = {}
    for base in ("/tmp", "/var/tmp"):
        for d in Path(base).glob("*/control"):
            try:
                out[str(d.parent)] = d.parent.stat().st_ctime
            except OSError:
                pass
    return out


def verdict_lines(text):
    return [l for l in text.splitlines() if l[20:23] == " | " and l[23:32].strip() in VERDICTS and l[32:33] == " "]


def mine_left(clone_marks, checkdirs, extra=()):
    """Alive processes that are mine: a command line naming one of my clones (as a path component), or a TMPDIR inside
    one of my check directories, or a command line that holds one of ``extra``."""
    found = table()
    left = []
    for p, (parent, state, cmd, tmp, pgrp, sid) in found.items():
        if state == "Z" or p == os.getpid():
            continue
        if any(mark.rstrip("/") + "/" in cmd for mark in clone_marks) and "/r32/P/tools/" not in cmd:
            left.append((p, kind(cmd)))
        elif tmp and any(tmp.startswith(d + "/") for d in checkdirs):
            left.append((p, kind(cmd)))
        elif any(word in cmd for word in extra):
            left.append((p, kind(cmd)))
    return left


def remove_dirs(dirs, say=print):
    for d in dirs:
        path = Path(d)
        if path.parent in (Path("/tmp"), Path("/var/tmp")) and path.name.startswith("tmp") and (path / "control").is_dir():
            shutil.rmtree(path, ignore_errors=True)
            say(f"removed my check directory {path}")


def records_since(record, size_before):
    try:
        with open(record, "rb") as f:
            f.seek(size_before)
            return f.read().decode(errors="replace")
    except OSError:
        return ""


def wait_for_no_mine_running(say=print):
    if FLAG.exists():
        say("mine.running exists: waiting")
        while FLAG.exists():
            time.sleep(5)


def show_run(text, say=print, width=230):
    """The lines of a run but samples and the continuation lines of states (but their keys of interest)."""
    for line in text.splitlines():
        if " sample: " in line[:30]:
            continue
        if line.startswith("    ") and not line.startswith(("    commit", "    git status", "    hidden", "    directories", "    processes", "    variables", "    not read", "    python -m pip list: not", "    df -h")):
            continue
        say("    " + line[:width])
