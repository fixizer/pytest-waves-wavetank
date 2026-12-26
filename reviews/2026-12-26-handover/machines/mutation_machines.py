"""Run a full mutation check on several machines at the same time, one part at a time on each.

    python -B tests/mutation_machines.py FILE start [--dealt-with] [NAME ...]
    python -B tests/mutation_machines.py FILE look [--wait MINUTES]
    python -B tests/mutation_machines.py FILE stop [NAME ...]

Each machine has a queue of its own and runs it by itself: it needs neither the other machines nor a connection.  The
machine on which the script is called starts the queues, gathers the records and says how far the check is.

FILE is a TOML file outside of the repository, since it holds addresses:

    check = "/root/waves-check"     # the directory CHECK, with the same path on every machine
    commit = "0123..."              # the commit of the check, in full
    tests = 1775                    # the tests of the suite at that commit
    parts = 107                     # into how many parts the list is split

    [machine.pc]                    # without ssh: this machine
    options = "--nice -10 --cores 16-31"
    workers = 8
    share = 65                      # how many of the parts it gets
    [machine.board-1]
    ssh = "ssh -o BatchMode=yes root@192.0.2.1"
    options = "--nice -10 --cores 0-7"
    workers = 4
    share = 14

In CHECK every machine has clone/ and env/, and from the first start on
    queue.txt   a line for each run of tests/mutation_part.py: the name of its record, the environment whose Python runs
                it, and the arguments of the check: "part-001-of-107.txt env --part 1/107", or
                "by-name-1.txt env --part 1/1 'words from a name'".  The first start writes the parts into it; lines are
                added, or moved to another machine, by hand.
    records/    the records.  A line of queue.txt whose record is there has run, or has begun to.
    out/        what each run printed, for the case that it had no record yet
    queue.log   what the queue did and why it stopped
    stop        made by the command stop: the queue starts nothing more, and what runs goes on to its end
and the machine on which the script is called has gathered/NAME/ besides, copies of the records of each machine, made
anew at every look.

The queue of a machine starts the runs of queue.txt one after another.  Before each it reads the records of its machine
with tests/mutation_records.py.  It stops when that names anything to be dealt with before the next part, when a run
ended with an exit code other than 0 and 1, when its clone is not at the commit of the check, and when stop is there.
Then somebody deals with it, on that machine, and starts it again with --dealt-with, since some things are named until a
later part has shown that they are gone.

start compares the machines first: the commit, the tree, the list, the Python and its whole pip list, and the clocks.  It
starts none of them when one is not as it has to be.  look gathers the records, reads all of them together and prints what
is to be dealt with, what runs again by name and the verdicts so far.  It names a record by its machine and its path there,
"board-1:CHECK/records/part-004-of-107.txt": what is to be done with it is done on that machine.  When something is to be
reported to the user, it stops every machine.  With --wait it looks every minute and answers when a queue has stopped or
something new is to be dealt with, or else after so many minutes.

Exit codes of look: 0 when the check has passed by the rules of tests/mutation_records.py, 3 when something is to be done
(a queue has stopped before its end, or something is to be dealt with), 1 otherwise.  Of start and stop: 0, or 3 when a
machine is not as it has to be or does not answer.  2: a command line or a FILE that is not understood.
"""
import base64
import fcntl
import json
import os
import re
import shlex
import statistics
import subprocess
import sys
import time
import tomllib
from pathlib import Path

#: The seconds that a command on a machine may take.
LIMIT = 120
#: How far a clock may be off, in seconds: the lines of an entry on two machines are ordered by their times, and a run
#: of the tests takes more than a minute.
CLOCKS = 10
#: The minutes after which a machine that does not answer is told as such while look waits.
SILENT = 15

DEALT = ("  with a report to the user:", "  without one:")


# On the machine of a queue.


def _queue(check: Path, commit: str, tests: str, dealt: str, *before: str) -> int:
    """Run every line of queue.txt that has no record, one after another."""
    with open(check / "queue.lock", "w") as lock:
        for _ in range(20):  # look tries the lock as well, for a moment
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except OSError:
                time.sleep(0.1)
        else:
            return _log("the queue of this machine runs already", 3)
        try:
            _log(f"the queue starts: process group {os.getpgrp()}")
            known = _named(check, tests)
            if known and not dealt:
                return _log(f"stopped: to be dealt with: {'; '.join(known)}", 3)
            for text in known:
                _log(f"started with --dealt-with: {text}")
            while True:
                if (check / "stop").exists():
                    return _log("stopped: by the file stop", 3)
                run = next((run for run in _runs(check) if not (check / "records" / run[0]).exists()), None)
                if run is None:
                    return _log("ended: every line of queue.txt has its record", 0)
                head = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
                if head != commit:
                    return _log(f"stopped: the clone is at {head}", 3)
                record, environment, *arguments = run
                _log(f"{record} starts")
                with open(check / "out" / record, "a") as out:
                    code = subprocess.run(
                        [str(check / environment / "bin/python"), "tests/mutation_part.py", str(check / "records" / record),
                         *before, *arguments], stdin=subprocess.DEVNULL, stdout=out, stderr=out,
                    ).returncode
                _log(f"{record} ended with exit code {code}")
                named = [text for text in _named(check, tests) if text not in known]
                if named or code not in (0, 1):
                    last = (check / "out" / record).read_text(errors="replace").strip().splitlines()[-4:]
                    return _log(f"stopped: after {record}: {'; '.join(named or last)}", 3)
        except (OSError, ValueError) as error:
            return _log(f"stopped: {error}", 3)


def _log(text: str, code: int = 0) -> int:
    print(time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), text, flush=True)
    return code


def _runs(check: Path) -> list[list[str]]:
    runs = [shlex.split(line) for line in (check / "queue.txt").read_text().splitlines() if line.strip()]
    for run in runs:
        if len(run) < 3 or re.fullmatch(r"[\w.-]+\.txt", run[0]) is None or not (check / run[1] / "bin/python").exists():
            raise ValueError(f"queue.txt has a line that is not understood: {shlex.join(run)}")
    return runs


def _named(check: Path, tests: str) -> list[str]:
    """What tests/mutation_records.py names, over the records of this machine, before the next part starts."""
    records = sorted((check / "records").glob("*.txt"))
    return [text for texts in _dealt(_read(check, tests, records)[1]) for text in texts] if records else []


def _read(check: Path, tests: str, records: list[Path]) -> tuple[int, str]:
    run = subprocess.run(
        [str(check / "env/bin/python"), "-B", str(check / "clone/tests/mutation_records.py"), "--tests", tests,
         *map(str, records)], capture_output=True, text=True, stdin=subprocess.DEVNULL,
    )
    if run.returncode not in (0, 1):
        raise ValueError(f"the records cannot be read: {(run.stdout + run.stderr).strip()[-600:]}")
    return run.returncode, run.stdout


def _dealt(out: str) -> tuple[list[str], ...]:
    """The two lists of what is to be dealt with: with a report to the user and without one."""
    found: dict[str, list[str]] = {}
    into: list[str] | None = None
    for line in out.splitlines():
        if line in DEALT:
            into = found[line] = []
        elif into is not None and line.startswith("    "):
            into.append(line.strip())
        else:
            into = None
    if len(found) != len(DEALT) or not all(found.values()):
        raise ValueError("the output of tests/mutation_records.py is not what this script reads")
    return tuple([text for text in found[key] if text != "none"] for key in DEALT)


def _compare(check: Path) -> dict:
    def answer(*command: str) -> str:
        run = subprocess.run(command, cwd=check / "clone", capture_output=True, text=True, stdin=subprocess.DEVNULL)
        return run.stdout.strip() if not run.returncode else f"exit code {run.returncode}: {run.stdout}{run.stderr}"

    python = str(check / "env/bin/python")
    return {
        "time": time.time(), "commit": answer("git", "rev-parse", "HEAD"),
        "tree": answer("git", "status", "--porcelain", "--untracked-files=all"),
        "list": answer("sh", "-c", f"{shlex.quote(python)} -B tests/mutation_list.py >&2"),
        "versions": answer(python, "-V") + "\n" + answer(python, "-m", "pip", "list"),
    }


def _start(check: Path, queue: str, *arguments: str) -> dict:
    for name in ("records", "out"):
        (check / name).mkdir(exist_ok=True)
    if not (check / "queue.txt").exists():
        (check / "queue.new").write_text(queue)
        (check / "queue.new").rename(check / "queue.txt")
    (check / "stop").unlink(missing_ok=True)
    with open(check / "queue.log", "a+") as log:
        size = log.seek(0, os.SEEK_END)
        process = subprocess.Popen(
            [str(check / "env/bin/python"), "-B", "tests/mutation_machines.py", "--here", "queue", str(check), *arguments],
            cwd=check / "clone", stdin=subprocess.DEVNULL, stdout=log, stderr=log, start_new_session=True,
        )
        told = ""
        for _ in range(100):  # until it runs a part or has ended
            log.seek(size)
            told = log.read()
            if process.poll() is not None or " starts\n" in told:
                break
            time.sleep(0.2)
    return {"told": told, "runs": process.poll() is None}


def _look(check: Path) -> dict:
    running = False
    if (check / "queue.lock").exists():
        with open(check / "queue.lock") as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_SH | fcntl.LOCK_NB)
            except OSError:
                running = True
    log = (check / "queue.log").read_text(errors="replace").splitlines() if (check / "queue.log").exists() else []
    records = {file.name: file.read_bytes() for file in sorted((check / "records").glob("*.txt"))}
    queue = (check / "queue.txt").read_text() if (check / "queue.txt").exists() else ""
    lines = [line.split()[0] for line in queue.splitlines() if line.strip()]
    left = [name for name in lines if name not in records]
    if running and log and log[-1].endswith(" starts"):
        records.pop(log[-1].split()[1], None)  # it has no end yet, so tests/mutation_records.py would name it
    return {
        "running": running, "log": log[-1:], "left": left, "lines": len(lines),
        "records": {name: base64.b64encode(data).decode() for name, data in records.items()},
    }


def _stop(check: Path) -> dict:
    (check / "stop").touch()
    return {}


HERE = {"compare": _compare, "start": _start, "look": _look, "stop": _stop}


# On the machine on which the script is called.


class Trouble(Exception):
    """A machine does not answer, or not as it should."""


class Check:
    def __init__(self, file: Path) -> None:
        told = tomllib.loads(file.read_text())
        self.directory, self.commit = Path(told["check"]), str(told["commit"])
        self.tests, self.parts = str(told["tests"]), int(told["parts"])
        self.machines: dict[str, dict] = told["machine"]
        if sum(machine["share"] for machine in self.machines.values()) != self.parts:
            raise ValueError("the shares of the machines are not the parts of the check")

    def on(self, name: str, command: str, *rest: str) -> dict:
        """Call a function of the first half of this file on the machine: this file goes there as the program."""
        line = [str(self.directory / "env/bin/python"), "-I", "-", "--here", command, str(self.directory), *rest]
        ssh = shlex.split(self.machines[name].get("ssh", ""))
        if ssh:
            line = [*ssh, shlex.join(line)]
        try:
            run = subprocess.run(line, input=Path(__file__).read_text(), capture_output=True, text=True, timeout=LIMIT)
            if not run.returncode:
                return json.loads(run.stdout)
            why = f"exit code {run.returncode}: {run.stderr.strip()[-600:]}"
        except (subprocess.TimeoutExpired, ValueError) as error:
            why = type(error).__name__
        for word in {word for word in ssh for word in (word, word.rpartition("@")[2])} if ssh else ():
            if re.search(r"[.@:]", word):
                why = why.replace(word, name)
        raise Trouble(f"does not answer as it should: {why}")

    def queues(self) -> dict[str, str]:
        """The lines of queue.txt for each machine: the parts with an entry of scheduler.py first, on every machine."""
        sys.path.insert(0, str(self.directory / "clone/tests"))
        import mutation_check

        files, width = [entry.file for entry in mutation_check.MUTATIONS], len(str(self.parts))
        order = sorted(range(1, self.parts + 1), key=lambda part: "scheduler.py" not in files[slice(
            *mutation_check._bounds(len(files), part, self.parts))])
        given: dict[str, list[str]] = {name: [] for name in self.machines}
        for part in order:  # to the machine that has the smallest piece of its share so far
            name = min(given, key=lambda name: (len(given[name]) + 1) / max(self.machines[name]["share"], 1e-9))
            given[name].append(f"part-{part:0{width}}-of-{self.parts}.txt env --part {part}/{self.parts}\n")
        return {name: "".join(lines) for name, lines in given.items()}


def _start_all(check: Check, names: list[str], dealt: bool) -> int:
    answers, wrong = {}, False
    for name in names:
        before = time.time()
        try:
            answers[name] = found = check.on(name, "compare")
        except Trouble as trouble:
            print(f"{name}: {trouble}")
            wrong = True
            continue
        told = []
        if found["commit"] != check.commit:
            told.append(f"its clone is at {found['commit']}")
        if found["tree"]:
            told.append(f"its tree is not clean: {found['tree']}")
        if found["list"]:
            told.append(f"tests/mutation_list.py: {found['list'][-600:]}")
        if found["versions"] != next(iter(answers.values()))["versions"]:
            told.append(f"its versions are not those of {next(iter(answers))}: {found['versions']}")
        if not before - CLOCKS <= found["time"] <= time.time() + CLOCKS:
            told.append(f"its clock is {found['time'] - before:+.0f} s from that of this machine")
        print(f"{name}: {'; '.join(told) or 'as it has to be'}")
        wrong |= bool(told)
    if wrong:
        print("nothing was started")
        return 3
    print(next(iter(answers.values()))["versions"])
    queues = check.queues()
    for name in names:
        machine = check.machines[name]
        try:
            answer = check.on(
                name, "start", queues[name], check.commit, check.tests, "dealt" if dealt else "",
                *shlex.split(machine["options"]), "--", "--workers", str(machine["workers"]),
            )
        except Trouble as trouble:
            answer = {"told": str(trouble), "runs": False}
        wrong |= not answer["runs"] and " ended: " not in answer["told"]
        print(f"{name}:\n    " + answer["told"].strip().replace("\n", "\n    "))
    return 3 if wrong else 0


def _stop_all(check: Check, names: list[str]) -> int:
    wrong = False
    for name in names:
        try:
            check.on(name, "stop")
            print(f"{name}: starts nothing more")
        except Trouble as trouble:
            wrong = True
            print(f"{name}: {trouble}")
    return 3 if wrong else 0


def _look_at_all(check: Check, minutes: float) -> int:
    end, first, silent = time.monotonic() + 60 * minutes, None, {}
    told: dict[str, dict] = {}
    while True:
        for name in check.machines:
            try:
                told[name] = check.on(name, "look")
                silent.pop(name, None)
            except Trouble as trouble:
                silent.setdefault(name, (time.monotonic(), str(trouble)))
        for name, found in told.items():
            _gather(check.directory / "gathered" / name, found["records"])
        records = sorted((check.directory / "gathered").glob("*/*.txt"))
        code, out, report, dealt = 1, "no run has ended yet\n", [], []
        try:
            if records:
                code, out = _read(check.directory, check.tests, records)
                for name in check.machines:  # what is done with a record is done on its machine, not with the copy
                    out = out.replace(f"{check.directory / 'gathered' / name}/", f"{name}:{check.directory / 'records'}/")
                report, dealt = _dealt(out)
        except ValueError as error:
            code, out, report = 3, f"{error}\n", [str(error)]
        seen = (
            report, dealt, {name for name, found in told.items() if not found["running"]},
            {name for name, (since, _) in silent.items() if time.monotonic() - since > 60 * SILENT},
        )
        first = first or seen
        if seen != first or time.monotonic() >= end or not any(found["running"] for found in told.values()):
            break
        time.sleep(60)
    (check.directory / "gathered/mutation-records-output.txt").write_text(out)
    undone = False
    for name in check.machines:
        if name in silent:
            print(f"{name}: {silent[name][1]}")
        if name in told:
            found = told[name]
            stopped = not found["running"] and bool(found["left"] or " ended: " not in " ".join(found["log"]))
            undone |= stopped
            print(f"{name}: {'runs' if found['running'] else 'HAS STOPPED' if stopped else 'has run every line'}; "
                  f"{found['lines'] - len(found['left'])} of {found['lines']} begun; {' '.join(found['log'])}")
            _times(check.directory / "gathered" / name)
    print(out[max(out.find("TO BE DEALT WITH"), 0):].partition("\nRUNS OF ANOTHER COMMIT")[0])
    if report:
        print("something is to be reported to the user, so no machine starts another part:")
        _stop_all(check, list(check.machines))
    return 3 if report or dealt or undone else code


def _gather(directory: Path, records: dict[str, str]) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    for file in directory.glob("*.txt"):
        if file.name not in records:
            file.unlink()
    for name, data in records.items():
        (directory / name).write_bytes(base64.b64decode(data))


def _times(directory: Path) -> None:
    """The seconds that the runs of the entries took, and those that took more than twice as long as most."""
    runs: list[tuple[int, str]] = []
    for file in sorted(directory.glob("*.txt")):
        entry = None
        for line in file.read_text(errors="replace").splitlines():
            line = line.partition(" ")[2]
            if found := re.match(r"\| (?:killed   |SURVIVED |BROKEN   ) (.*)", line):
                entry = found[1].partition(": ")[0]
            elif entry is not None and (found := re.match(r"this run: (\d+) s, ", line)):
                runs.append((int(found[1]), entry))
                entry = None
    if runs:
        middle = statistics.median(seconds for seconds, _ in runs)
        long = [f"{entry} ({seconds} s)" for seconds, entry in runs if seconds > 2 * middle]
        print(f"    {len(runs)} entries, {min(runs)[0]} to {max(runs)[0]} s, half of them below {middle:.0f} s; more than "
              f"twice as long: {'; '.join(long) or 'none'}")


def main(argv: list[str]) -> int:
    if argv[:2] == ["--here", "queue"]:
        return _queue(Path(argv[2]), *argv[3:])
    if argv[:1] == ["--here"]:
        print(json.dumps(HERE[argv[1]](Path(argv[2]), *argv[3:])))
        return 0
    try:
        check, (command, *rest) = Check(Path(argv[0])), argv[1:]
        minutes = 0.0
        if command == "look" and rest:
            option, value = rest
            rest, minutes = [], float(value)
            if option != "--wait":
                raise ValueError(f"not understood: {option}")
        dealt = command == "start" and "--dealt-with" in rest
        names = [name for name in rest if not (dealt and name == "--dealt-with")] or list(check.machines)
        if command not in ("start", "look", "stop") or not set(names) <= set(check.machines):
            raise ValueError(f"not understood: {shlex.join(argv[1:])}")
    except (OSError, ValueError, KeyError, IndexError, TypeError) as error:
        print(f"{error!r}\n{__doc__.split(chr(10) + chr(10))[1]}")
        return 2
    if command == "start":
        return _start_all(check, names, dealt)
    return _stop_all(check, names) if command == "stop" else _look_at_all(check, minutes)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
