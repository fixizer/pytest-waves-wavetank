"""watch.py PID RECORD OUT [SECONDS]: while process PID lives, note every process below it (once, when first seen):
its command, niceness, allowed cores, and the variables of interest in its environment; note the niceness and the
cores of every thread of PID itself; and note when each new line of RECORD appears (polled every 20 ms)."""
import os, sys, time
from pathlib import Path

pid, record, out = int(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
limit = float(sys.argv[4]) if len(sys.argv) > 4 else 300
NAMES = ("CI", "TMPDIR", "TEMP", "TMP", "SECRET_TOKEN", "NARROW_ENTRIES", "COLUMNS")
seen: dict[int, str] = {}
threads: dict[int, str] = {}
offset = record.stat().st_size if record.exists() else 0
start_offset = offset
lines_seen = 0

def stat_of(path: Path):
    text = path.read_text()
    fields = text.rsplit(")", 1)[1].split()
    return int(fields[1]), int(fields[2]), int(fields[16])  # ppid, pgrp, nice

def allowed(path: Path) -> str:
    for line in path.read_text().splitlines():
        if line.startswith("Cpus_allowed_list:"):
            return line.split()[1]
    return "?"

def describe(number: int) -> str:
    directory = Path("/proc") / str(number)
    ppid, pgrp, nice = stat_of(directory / "stat")
    command = (directory / "cmdline").read_bytes().decode(errors="replace").replace("\0", " ").strip()
    environment = dict(
        item.split("=", 1) for item in (directory / "environ").read_bytes().decode(errors="replace").split("\0") if "=" in item
    )
    shown = {name: environment[name] for name in environment if name in NAMES or name.startswith(("PYTEST", "PYTHON"))}
    sid = os.getsid(number)
    return (f"pid {number} ppid {ppid} pgrp {pgrp} sid {sid} nice {nice} cores {allowed(directory / 'status')} "
            f"stdin {os.readlink(directory / 'fd/0')} stdout {os.readlink(directory / 'fd/1')[:60]} cwd {os.readlink(directory / 'cwd')[-40:]}\n"
            f"        command: {command[:230]}\n        environment of interest: {shown}")

end = time.time() + limit
with open(out, "a") as log:
    def note(text: str) -> None:
        log.write(f"{time.time():.3f} {text}\n"); log.flush()
    note(f"watching {pid}")
    while time.time() < end and Path(f"/proc/{pid}").exists():
        parents = {}
        for directory in Path("/proc").iterdir():
            if directory.name.isdigit():
                try:
                    parents[int(directory.name)] = stat_of(directory / "stat")[0]
                except (OSError, IndexError, ValueError):
                    pass
        below, grew = {pid}, True
        while grew:
            more = {c for c, p in parents.items() if p in below} - below
            below |= more; grew = bool(more)
        for number in sorted(below):
            try:
                if number not in seen:
                    seen[number] = describe(number)
                    note("process " + seen[number])
                else:
                    _, _, nice = stat_of(Path(f"/proc/{number}/stat"))
                    cores = allowed(Path(f"/proc/{number}/status"))
                    key = f"nice {nice} cores {cores}"
                    if key not in seen[number].split("\n")[0]:
                        note(f"CHANGED pid {number}: {key}")
                        seen[number] = seen[number].replace("nice", "was-nice", 1) + " " + key
            except (OSError, IndexError, ValueError):
                pass
        try:
            for task in Path(f"/proc/{pid}/task").iterdir():
                _, _, nice = stat_of(task / "stat")
                text = f"thread {task.name} of {pid}: nice {nice} cores {allowed(task / 'status')}"
                if threads.get(int(task.name)) != text:
                    threads[int(task.name)] = text
                    note(text)
        except OSError:
            pass
        try:
            size = record.stat().st_size
            if size > offset:
                with open(record, "rb") as file:
                    file.seek(offset)
                    data = file.read(size - offset)
                offset = size
                for line in data.decode(errors="replace").splitlines():
                    if not line.startswith("    "):
                        note("record line: " + line[:150])
        except OSError:
            pass
        time.sleep(0.02)
    note(f"done: {len(seen)} processes seen")
