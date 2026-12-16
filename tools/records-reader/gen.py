#!/usr/bin/env python3
"""Generator of synthetic records of tests/mutation_part.py in form 4 (e8d91e0), for the review of e8d91e0.

The text of a state, of a sample and of a "this run" line is built with the format strings of
tests/mutation_part.py at e8d91e0 (the header with its form 4, the mark "| " in front of every line of the check, the
keys of a state with the new key of the files hidden from git status, "variables taken out of the environment" in
every state of a part, "not read: ..." for a command that failed, the suffix of the temporary directory, "the check
ended otherwise", the line of a failure of the script and its state "after the script failed", the line of a signal
that came after the end of the check, and the mark " <<the line was cut here>>" at the end of a line that was cut);
the pip list and the df lines are taken from a real record of the implementer's trials of e8d91e0
(3409401/records/a-byname.txt).  The helper's command lines (tempdir, deadlock, part, inject, conditions) are those
of docs/design/part_trials.py at e8d91e0.

    from gen import *          # used by cases.py, which writes the cases below cases/

A run is built step by step (Run), or whole by part() and by_name().  Times are seconds since the epoch, UTC.
"""
from __future__ import annotations

import calendar
import importlib.util
import json
import shlex
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE / "repo"
CASES = HERE / "cases"
REAL = Path("/root/pytest-waves-check/trials/r4/3409401/records/a-byname.txt")

HEAD = subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO, capture_output=True, text=True, check=True).stdout.strip()
OTHER_COMMIT = "2884f2d0" + "1" * 56

FORM_HEADER = "tests/mutation_part.py, form 4, "
MARK = "| "
CUT = " <<the line was cut here>>"
GIVEN = " (given by docs/design/part_trials.py tempdir)"
TAKEN_OUT = "variables taken out of the environment:"
SET_HERE = "variables of the list that are set in the environment of this command:"
HIDDEN = (
    "hidden from git status (files marked assume-unchanged or skip-worktree, and untracked files that git ignores, "
    "but those below __pycache__/ and src/pytest_waves.egg-info/):"
)


def _names(repo: Path) -> list[str]:
    spec = importlib.util.spec_from_file_location(f"mutation_check_{abs(hash(str(repo)))}", repo / "tests" / "mutation_check.py")
    module = importlib.util.module_from_spec(spec)  # type: ignore[arg-type]
    sys.modules[spec.name] = module  # type: ignore[union-attr]
    spec.loader.exec_module(module)  # type: ignore[union-attr]
    return [mutation.name for mutation in module.MUTATIONS]


NAMES = _names(REPO)
COUNT = len(NAMES)
TESTS = 592
PARTS = 29
T0 = calendar.timegm(time.strptime("2026-12-16T00:00:00Z", "%Y-%m-%dT%H:%M:%SZ"))

CHECK_DIR = "/root/pytest-waves-check/stage-8"
ENV = f"{CHECK_DIR}/env/bin/python"
ENV_380 = f"{CHECK_DIR}/env-xdist-3.8.0/bin/python"
CHECK = f"{CHECK_DIR}/clone/tests/mutation_check.py"


def _real_pip() -> list[str]:
    lines = REAL.read_text().split("\n")
    start = lines.index("    python -m pip list:") + 1
    end = next(index for index in range(start, len(lines)) if lines[index].startswith("    variables "))
    pip = [line[4:] for line in lines[start:end]]
    return [line.replace("/root/workspace/pytest-waves", f"{CHECK_DIR}/clone") if line.startswith("pytest-waves ") else line for line in pip]


PIP = _real_pip()
PIP_380 = [line.replace("3.9.0", "3.8.0") if line.startswith("pytest-xdist ") else line for line in PIP]
PIP_MORE = sorted([*PIP[2:], "pytest-dependency  0.6.0"], key=str.lower)
PIP_MORE = [*PIP[:2], *PIP_MORE]
DF = "Filesystem      Size  Used Avail Use% Mounted on\ntmpfs           7.8G  4.2G  3.7G  54% /tmp"

FIVE = [
    "tests/test_node_ids.py::test_two_services_whose_only_configuration_file_is_in_the_first_are_a_configuration_error[sequential]",
    "tests/test_node_ids.py::test_two_services_whose_only_configuration_file_is_in_the_first_are_a_configuration_error[parallel]",
    "tests/test_node_ids.py::test_file_that_lf_skips_counts[sequential]",
    "tests/test_node_ids.py::test_file_that_lf_skips_counts[parallel]",
    "tests/test_registration.py::test_plugin_can_be_blocked_by_its_name",
]
OTHERS = [
    "tests/test_failure.py::test_failed_wave_blocks_the_later_waves[sequential]",
    "tests/test_failure.py::test_failed_wave_blocks_the_later_waves[parallel]",
    "tests/test_order.py::test_waves_run_in_the_order_of_their_names[sequential]",
    'tests/test_failure.py::test_skip_and_xfail_do_not_fail_the_wave[pytest.skip("not here")-skipped-parallel]',
    "tests/test_failure.py::test_error_in_setup_or_teardown_fails_the_wave[teardown-passed, error-parallel]",
    "tests/test_stop.py::test_stop_reaches_the_group[sequential]",
    "tests/test_stop.py::test_stop_reaches_the_group[parallel]",
]

MARKS = {
    "file": "a file that pytest would read ({})",
    "space": "less than 500 MB free in the temporary directory",
    "memory": "less than 1024 MB of memory available",
    "oom": "an out-of-memory kill",
    "load": "a load of 16 or more",
    "gap": "two samples more than 60 s apart",
    "stall": "its first sample came less than 1 s after the first sample that followed a gap of more than 60 s: the script stood still",
}
STRAY = "/tmp/pytest.ini"


def utc(moment: int) -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(moment))


def at(text: str) -> int:
    return calendar.timegm(time.strptime(text, "%Y-%m-%dT%H:%M:%SZ"))


def bounds(k: int, n: int, count: int = COUNT) -> tuple[int, int]:
    """The entries of part K/N, from 1, both included."""
    return (k - 1) * count // n + 1, k * count // n


def cut_text(text: str, at_text: str, keep: int, mark: bool = True, occurrence: int = 0) -> str:
    """The text up to ``keep`` characters into the ``occurrence``-th ``at_text``, as a record that filled there
    leaves it; with ``mark`` the next run's mark and the end of the line follow."""
    index = -1
    for _ in range(occurrence + 1):
        index = text.index(at_text, index + 1)
    head = text[: index + keep]
    assert not head.endswith("\n"), head[-60:]
    return head + (CUT + "\n" if mark else "")


class Run:
    """One run of tests/mutation_part.py, written line by line as the script of ea6c291 writes it."""

    def __init__(self, record: str, arguments: list[str], start: int, **defaults: object) -> None:
        self.record = record
        self.arguments = list(arguments)
        self.t = start
        self.out: list[str] = []
        self.defaults: dict = {
            "commit": HEAD, "status": [], "hidden": [], "python": ENV, "version": "3.15.2", "pip": PIP, "unset": [],
            "nice": -10, "cores": "4,5,6,7", "anyway": False, "temporary": "/tmp", "note": "", "files": [], "kills": 0,
            "directories": [], "processes": [], "options": ["--nice", "-10", "--cores", "4-7"], "unread": {},
            "helper": None, "given": None, "script": "tests/mutation_part.py",
        } | defaults
        if self.defaults["helper"] in ("tempdir", "conditions") and self.defaults["given"]:
            self.defaults["temporary"] = self.defaults["given"] + ("/sub" if self.defaults["helper"] == "conditions" else "")
            self.defaults["note"] = GIVEN
        self.entries: list[str] = []  # the verdicts of the lines written
        self.load, self.memory, self.space = 1.5, 8000, 3700

    # the lines of the script

    def line(self, text: str, moment: int | None = None) -> "Run":
        self.out.append(f"{utc(self.t if moment is None else moment)} {text}")
        return self

    def check(self, text: str, moment: int | None = None) -> "Run":
        """A line of the check, with its mark."""
        return self.line(MARK + text, moment)

    def command_line(self) -> list[str]:
        d = self.defaults
        options = [*(["--start-anyway"] if d["anyway"] else []), *d["options"]]
        helper = d["helper"] or ""
        if helper == "tempdir":
            return [d["python"], "docs/design/part_trials.py", "tempdir", d["given"], self.record, *options, "--", *self.arguments]
        if helper == "conditions":
            return [d["python"], "docs/design/part_trials.py", "conditions", d["given"], self.record, *options, "--", *self.arguments]
        if helper == "part":
            return [d["python"], "docs/design/part_trials.py", "part", self.record, *options, "--", *self.arguments]
        if helper == "deadlock":
            return [d["python"], "docs/design/part_trials.py", "deadlock", self.record, *self.arguments]
        if helper.startswith("inject:"):
            return [d["python"], "docs/design/part_trials.py", "inject", helper[7:], self.record, *self.arguments]
        return [d["python"], d.get("script", "tests/mutation_part.py"), self.record, *options, "--", *self.arguments]

    def header(self) -> "Run":
        return self.line(FORM_HEADER + "a part: " + shlex.join(self.command_line()))

    def state(self, label: str, form: str = "after", **over: object) -> "Run":
        """``form`` is before, after or alone, as the script has it."""
        f = self.defaults | over
        unread: dict = f["unread"]

        def answer(key: str, value: str) -> str:
            if key in unread:
                return f"{key} not read: {unread[key]}"
            return key + value if not value or value.startswith("\n") else f"{key} {value}"

        lines = [
            f"state {label}",
            answer("commit:", f["commit"]),
            answer("git status --porcelain --untracked-files=all:", "empty" if not f["status"] else "NOT EMPTY\n" + "\n".join(f["status"])),
            answer(HIDDEN, "none" if not f["hidden"] else "\n" + "\n".join(f["hidden"])),
            f"python: {f['python']} {f['version']}",
            answer("python -m pip list:", "\n" + "\n".join(f["pip"]) if f["pip"] else ""),
            f"{TAKEN_OUT if form != 'alone' else SET_HERE} " + (", ".join(f["unset"]) or "none"),
        ]
        if form == "before":
            lines += [
                f"niceness: {f['nice']}; cores: {f['cores']}",
                "started with --start-anyway: " + ("yes: the lines of this part do not count for a full check" if f["anyway"] else "no"),
            ]
        note = f["note"]
        if note == "not-tmp":
            note = " (not /tmp)" if form != "alone" else " (not /tmp: this state did not look where the check works)"
        lines += [
            f"temporary directory: {f['temporary']}{note}",
            "files that pytest would read as its configuration, there and above: " + (", ".join(f["files"]) or "none"),
            answer(f"df -h {f['temporary']}:", "\n" + DF),
            answer("out-of-memory kills (oom_kill in /proc/vmstat):", str(f["kills"])),
            "directories of a check in the temporary directory: " + (", ".join(f["directories"]) or "none"),
            "processes of a check, of its runs or of tests/mutation_part.py:" + (" none" if not f["processes"] else "\n" + "\n".join(f["processes"])),
        ]
        return self.line("\n    ".join(part for text in lines for part in text.split("\n")))

    def before(self, **over: object) -> "Run":
        self.header()
        return self.state("before", "before", **over)

    def refuse(self, reasons: str) -> "Run":
        return self.line("start refused, exit code 2: " + reasons)

    def although(self, reasons: str) -> "Run":
        return self.line("started with --start-anyway although: " + reasons)

    def command(self) -> "Run":
        self.line("command: " + shlex.join([self.defaults["python"], CHECK, *self.arguments]))
        return self.sample()

    def sample(self, files: tuple[str, ...] | list[str] = (), **over: object) -> "Run":
        load, memory, space, kills = (over.get(key, default) for key, default in (("load", self.load), ("memory", self.memory), ("space", self.space), ("kills", self.defaults["kills"])))
        return self.line(
            f"sample: load {load:.2f}, waited for a processor 2617.2 s, memory available {memory} MB, "
            f"out-of-memory kills {kills}, temporary directory {space} MB free, "
            f"configuration files: {', '.join(files) or 'none'}"
        )

    def this_run_text(self, took: int, marks: tuple[str, ...] | list[str] = (), files: tuple[str, ...] | list[str] = ()) -> str:
        files = list(files) or ([STRAY] if "file" in marks else [])
        gap = 73.3 if "gap" in marks else 15.1
        load = 17.25 if "load" in marks else self.load
        memory = 1023 if "memory" in marks else self.memory
        space = 440 if "space" in marks else self.space
        kills = 1 if "oom" in marks else 0
        text = (
            f"{took} s, {took // 15 + 2} samples at most {gap:.1f} s apart, load at most {load:.2f}, "
            f"waited for a processor 0.3 s, memory available at least {memory} MB, out-of-memory kills {kills}, "
            f"temporary directory at least {space} MB free, configuration files: {', '.join(files) or 'none'}"
        )
        order = ("file", "space", "memory", "oom", "load", "gap", "stall")
        reasons = [MARKS[mark].format(", ".join(files)) for mark in order if mark in marks or (mark == "file" and files)]
        return text + ("; DOES NOT COUNT: " + "; ".join(reasons) if reasons else "")

    def this_run(self, took: int, marks: tuple[str, ...] | list[str] = (), files: tuple[str, ...] | list[str] = ()) -> "Run":
        return self.line("this run: " + self.this_run_text(took, marks, files))

    # the lines of the check

    def first(self, text: str | None = None) -> "Run":
        if text is None:
            words = [a for i, a in enumerate(self.arguments) if a != "--part" and (i == 0 or self.arguments[i - 1] != "--part")]
            last = len(self.arguments) - 1 - self.arguments[::-1].index("--part")
            k, n = map(int, self.arguments[last + 1].split("/"))
            count = COUNT if not words else sum(1 for name in NAMES if any(word in name for word in words))
            first, last = bounds(k, n, count)
            text = f"part {k}/{n}: entries {first} to {last} of the {count} selected"
        return self.check(text)

    def _verdict(self, text: str, took: int, sample_files, line_files=()) -> None:
        self.t += took - 15 if took > 15 else 0
        self.sample(sample_files)
        self.t += 15 if took > 15 else took
        self.check(text)
        self.sample(line_files)

    def control(self, number: object = TESTS, failed: bool = False, took: int = 360, marks=(), this_run: bool = True,
                files=(), sample_files=(), output: list[str] | None = None, line_files=()) -> "Run":
        text = "FAILED    control (no change): the tests do not pass as they are" if failed else f"ok        control (no change): {number} tests passed"
        if failed and output is None:
            output = [
                "FAILED tests/test_node_ids.py::test_file_that_lf_skips_counts[parallel] - AssertionError: assert 1 == 0",
                "1 failed, 591 passed in 351.20s (0:05:51)",
            ]
        self._verdict(text, took, sample_files, line_files)
        if this_run:  # the script writes it before the next line of the check that is no failing test
            self.this_run(took, marks, files)
        for line in output or []:
            self.check(line)
        return self

    def entry(self, name: object, verdict: str = "killed", failed: int = 7, listed: list[str] | None = None,
              took: int = 360, marks=(), this_run: bool = True, files=(), sample_files=(), output: list[str] | None = None,
              detail: str | None = None, more: bool | None = None, line_files=(), this_run_text: str | None = None,
              this_run_first: bool = False) -> "Run":
        if isinstance(name, int):
            name = NAMES[name - 1]
        if detail is None:
            detail = {
                "killed": f"tests failed: {failed}", "SURVIVED": "all tests passed",
                "STALE": "the text stands 0 times in plugin.py", "BROKEN": "pytest ended with exit code 4 and no test result",
            }[verdict]
        extra: list[str] = []
        if verdict == "killed":
            if listed is None:
                listed = OTHERS[: min(failed, 4)]
            extra = [" " * 12 + test for test in listed]
            if (failed > 4) if more is None else more:
                extra.append(" " * 12 + "...")
        self._verdict(f"{verdict:9} {name}: {detail}", took, sample_files, line_files)
        if this_run_first and this_run:  # the "this run" line before the failing tests, as after a signal
            self.this_run(took, marks, files)
            this_run = False
        for line in extra:
            self.check(line)
        if this_run_text is not None:
            self.line("this run: " + this_run_text)
            this_run = False
        if verdict == "BROKEN":
            if this_run:
                self.this_run(took, marks, files)
            for line in output if output is not None else ["ERROR: usage: __main__.py [options] [file_or_dir] [file_or_dir] [...]", "__main__.py: error: unrecognized arguments: --no-waves", ""]:
                self.check(line)
        elif this_run:
            self.this_run(took, marks, files)
        self.entries.append(verdict)
        return self

    def finish(self, exit_code: int | None = None, state: bool = True, counts: bool = True, **over: object) -> "Run":
        if counts:
            self.check(", ".join(f"{self.entries.count(verdict)} {verdict}" for verdict in ("killed", "SURVIVED", "STALE", "BROKEN")))
        if exit_code is None:
            exit_code = 0 if all(verdict == "killed" for verdict in self.entries) else 1
        self.line(f"exit code: {exit_code}")
        if exit_code not in (0, 1):
            how = f"by signal {-exit_code}" if exit_code < 0 else f"with exit code {exit_code}"
            self.line(f"the check ended otherwise, {how}: tests/mutation_part.py exits with 4")
        if state:
            self.t += 1
            self.state("after", "after", **over)
        return self

    def cut(self, number: int = 15, state: bool = True, **over: object) -> "Run":
        self.t += 3
        self.line(f"cut off by signal {number}")
        if state:
            self.t += 1
            self.state("after the part was cut off", "after", **({"directories": ["/tmp/tmpq3x9l2ab"]} | over))
        return self

    def failed(self, reason: str = "the record cannot be written: [Errno 28] No space left on device") -> "Run":
        return self.line(f"tests/mutation_part.py failed: {reason}")

    def failed_state(self, reason: str = "RuntimeError('a failure of the script')", **over: object) -> "Run":
        """A failure that ends the processes and writes the state after (1.5 of the block of ea6c291)."""
        self.t += 1
        self.failed(reason)
        self.t += 1
        return self.state("after the script failed", "after", **over)

    def late(self, number: int = 15) -> "Run":
        """The line of a signal that came after the end of the check (1.6)."""
        return self.line(f"signal {number} came after the end of the check: tests/mutation_part.py exits with {128 + number}")

    def text(self) -> str:
        return "\n".join(self.out) + "\n"

    @property
    def end(self) -> int:
        return self.t


def state_alone(record: str, moment: int, label: str = "after the part was cut off", **defaults: object) -> str:
    """A run of the --state form."""
    run = Run(record, [], moment, **defaults)
    d = run.defaults
    if d["helper"] == "tempdir":
        command = [d["python"], "docs/design/part_trials.py", "tempdir", d["given"], record, "--state", label]
    elif d["helper"] == "part":
        command = [d["python"], "docs/design/part_trials.py", "part", record, "--state", label]
    else:
        command = [d["python"], d.get("script", "tests/mutation_part.py"), record, "--state", label]
    run.line(FORM_HEADER + "a state alone: " + shlex.join(command))
    run.state(label, "alone")
    return run.text()


def started(record: str, arguments: list[str], start: int, before: dict | None = None, **defaults: object) -> Run:
    """A run up to its command: the header, the state before and the command of the check."""
    run = Run(record, arguments, start, **defaults)
    run.before(**(before or {}))
    if run.defaults["anyway"] and before:
        reasons = [text for text, key in (("the tree is not clean", "status"), ("a file that pytest would read as its configuration: /tmp/tox.ini", "files"), ("a directory of a check: /tmp/tmpold", "directories")) if before.get(key)]
        if reasons:
            run.although("; ".join(reasons))
    run.t += 1
    return run.command()


def part(record: str, k: int, n: int, start: int, special: dict | None = None, control: dict | bool | None = None,
         stop_after: int | None = None, end: str = "finish", after: dict | None = None, before: dict | None = None,
         first: str | None = None, arguments: list[str] | None = None, finish: dict | None = None, **defaults: object) -> Run:
    """Part K/N of the whole list: every entry killed unless ``special`` says otherwise for its number.

    ``special[number]`` is a dict of arguments of Run.entry, or None for no line.  ``stop_after`` is the last
    entry that gets a line; ``end`` is finish, cut (with its state), cut-no-state, kill or none.
    """
    special = special or {}
    run = started(record, arguments if arguments is not None else ["--part", f"{k}/{n}"], start, before, **defaults)
    low, high = bounds(k, n)
    if first is not False:
        run.first(first)
    if control is False:  # it ends before the line of its control
        run.t += 100
        _end(run, end, after, finish)
        return run
    run.control(**(control or {}))
    if not (control or {}).get("failed"):
        for number in range(low, high + 1):
            if number in special and special[number] is None:
                continue
            run.entry(number, **special.get(number, {}))
            if stop_after == number:
                break
    _end(run, end, after, finish)
    return run


def whole(record: str, start: int, special: dict | None = None, control: dict | None = None, stop_after: int | None = None,
          end: str = "finish", after: dict | None = None, before: dict | None = None, **defaults: object) -> Run:
    """A run of the whole list, without --part."""
    special = special or {}
    run = started(record, [], start, before, **defaults)
    run.control(**(control or {}))
    for number in range(1, COUNT + 1):
        if number in special and special[number] is None:
            continue
        run.entry(number, **special.get(number, {}))
        if stop_after == number:
            break
    _end(run, end, after, None)
    return run


def by_name(record: str, numbers: list[int], start: int, special: dict | None = None, control: dict | None = None,
            end: str = "finish", after: dict | None = None, before: dict | None = None, words: list[str] | None = None,
            arguments: list[str] | None = None, first: str | None = None, finish: dict | None = None, **defaults: object) -> Run:
    """A run by name of the entries of these numbers: the words are their names unless given."""
    special = special or {}
    words = words if words is not None else [NAMES[number - 1] for number in numbers]
    run = started(record, arguments if arguments is not None else words, start, before, **defaults)
    if first is not None:
        run.check(first)
    if control is False:
        run.t += 100
    if control is not False:
        run.control(**(control or {}))
        if not (control or {}).get("failed"):
            for number in numbers:
                if number in special and special[number] is None:
                    continue
                run.entry(number, **special.get(number, {}))
    _end(run, end, after, finish)
    return run


def _end(run: Run, end: str, after: dict | None, finish: dict | None) -> None:
    if end == "finish":
        run.finish(**((finish or {}) | (after or {})))
    elif end == "cut":
        run.cut(**(after or {}))
    elif end == "cut-no-state":
        run.cut(state=False)
    elif end == "failed":
        run.failed()
    elif end == "failed-state":
        run.failed_state(**(after or {}))
    elif end == "exit2":  # the check ended with an exit code of its own before the rest, and the state after
        run.finish(exit_code=2, counts=False, **(after or {}))
    elif end not in ("kill", "none"):
        raise ValueError(end)


# The whole check, and the cases.

def part_name(k: int, n: int = PARTS) -> str:
    return f"part-{k:02d}-of-{n}.txt"


def record_path(name: str) -> str:
    return f"{CHECK_DIR}/records/{name}"


def starts(n: int = PARTS, t0: int = T0, run: int = 360, gap: int = 60) -> dict[int, int]:
    """When each part of the split starts, one after the other."""
    found, moment = {}, t0
    for k in range(1, n + 1):
        found[k] = moment
        low, high = bounds(k, n)
        moment += (high - low + 2) * run + gap
    found[n + 1] = moment
    return found


START = starts()
END = START[PARTS + 1]  # after the last part: where runs by name begin


def base_parts() -> dict[int, str]:
    return {k: part(record_path(part_name(k)), k, PARTS, START[k]).text() for k in range(1, PARTS + 1)}


def holder(number: int, n: int = PARTS) -> int:
    """The part of the split that holds the entry."""
    return next(k for k in range(1, n + 1) if bounds(k, n)[0] <= number <= bounds(k, n)[1])


class Cases:
    def __init__(self, directory: Path = CASES) -> None:
        self.directory = directory
        self.base = base_parts()
        self.made: list[str] = []
        (directory / "_base").mkdir(parents=True, exist_ok=True)
        for k, text in self.base.items():
            (directory / "_base" / part_name(k)).write_text(text)

    def base_path(self, k: int) -> str:
        return str(self.directory / "_base" / part_name(k))

    def case(self, name: str, files: dict[str, str | bytes] | None = None, *, expect: int | None, rule: str,
             drop: tuple[int, ...] | list[int] = (), replace: dict[int, str | bytes] | None = None, base: bool = True,
             order: str = "base-first", checkout: Path = REPO, tests: int = TESTS, choices: dict | None = None,
             records: list[str] | None = None, extra: list[str] | None = None, env: dict | None = None) -> None:
        """A case: the 29 parts of the base (without ``drop``, with ``replace``) and the files given.

        ``order``: base-first, files-first or reversed.  ``expect`` is the exit code that the rules give, by the
        reviewer's reading, or None where the rules leave it open.  ``extra`` replaces the script's usual
        ``--tests N`` (for the cases of its command line).
        """
        assert name not in self.made, name
        directory = self.directory / name
        directory.mkdir(parents=True, exist_ok=True)
        own: list[str] = []
        for filename, text in (files or {}).items():
            path = directory / filename
            if isinstance(text, bytes):
                path.write_bytes(text)
            else:
                path.write_text(text)
            own.append(str(path))
        parts: list[str] = []
        if base:
            for k in range(1, PARTS + 1):
                if k in drop:
                    continue
                if replace and k in replace:
                    path = directory / part_name(k)
                    value = replace[k]
                    if isinstance(value, bytes):
                        path.write_bytes(value)
                    else:
                        path.write_text(value)
                    parts.append(str(path))
                else:
                    parts.append(self.base_path(k))
        if records is None:
            records = {"base-first": parts + own, "files-first": own + parts, "reversed": (parts + own)[::-1]}[order]
        (directory / "case.json").write_text(json.dumps({
            "name": name, "checkout": str(checkout), "tests": tests, "records": records, "expect": expect,
            "rule": rule, "choices": choices or {}, "extra": extra, "env": env,
        }, indent=1))
        self.made.append(name)
