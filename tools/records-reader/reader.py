#!/usr/bin/env python3
"""The reviewer's own reader of the records of tests/mutation_part.py.

Written in phase 1 of the review of 2884f2d from the block (696098a-followup.txt, items 3.3, 3.4, 3.5,
3.10, 3.11, 4.2, 4.5), from section 6 of the plan at 2884f2d and from the format that tests/mutation_part.py
writes, WITHOUT tests/mutation_records.py.  It is the second opinion of the differential test.

    python -B reader.py --repo CHECKOUT --tests N [--json] [--choice KEY=VALUE ...] RECORD ...

CHECKOUT is the checkout whose tests/mutation_check.py holds the list and whose HEAD is the commit of the
check.  The exit code is 0, 1 or 2 as block item 3.10 has it.

Where the rules left a choice, the choice is in CHOICES below, with the default that this reader takes and
the other readings, so that a difference from the script can be traced to a reading.
"""
from __future__ import annotations

import calendar
import importlib.util
import json
import re
import shlex
import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

#: Every place where the rules left a choice: the key, the default, the other readings, and what it decides.
CHOICES = {
    # Which lines can be "the first line of an entry, by time, that meets" the rule of the five tests.
    #   own       lines of runs of the checkout's commit with the versions of the check (not listed apart)
    #   all       lines of every run given (also runs with 3.8.0, of another commit)
    #   counting  only lines that would count but for this rule
    "pool": ("own", ("own", "all", "counting")),
    # "the entries of a part that have no line ... until the entry has a later line that counts":
    #   later   a line that counts and is later than the start of that part
    #   any     any line that counts
    "noline": ("later", ("later", "any")),
    # An empty file: "no" record (exit code 2) or a record with no run ("none").
    "empty": ("no", ("no", "none")),
    # Whether a run without words that was started with --start-anyway holds its entries for the check
    # "the runs without words together hold entries 1 to n".
    "anyway_holds": ("yes", ("yes", "no")),
    # Whether a run without words with other versions than the check's holds its entries for that check.
    "versions_hold": ("yes", ("yes", "no")),
    # What the state after is compared in for "another Python": the whole line (path and version) or the version.
    "python_after": ("line", ("line", "version")),
    # A line "killed" with at most five failing tests of which none is listed (cut off before they were written):
    # "those listed are all among the five" holds for none listed ("meets") or not ("not").
    "none_listed": ("meets", ("meets", "not")),
    # Which run is the measure of the versions where the records hold a part: the first run without words
    # that started a check ("started"), or also one that was refused or started with --start-anyway.
    "measure": ("started", ("started", "strict")),
    # An entry with a line SURVIVED or BROKEN is named to run again "until the entry has a later line that
    # counts": for every such line ("each") or only while its last line of all is such a line ("last").
    "again_ab": ("each", ("each",)),
    # The choices below were added in phase 2, after the first comparison: each names a reading that the script
    # takes and the reader did not.  SCRIPT_PROFILE sets them all, for a comparison in which only what is not
    # yet explained shows.
    # A line STALE: counts like any line ("counts") or never counts ("never", the script).
    "stale": ("counts", ("counts", "never")),
    # A run started with --start-anyway: its lines do not count but are lines of the check ("own"), or it is
    # left out like a run that is listed apart ("apart", the script).
    "anyway": ("own", ("own", "apart")),
    # Which runs are looked at for a name that the list lacks: every run of the checkout's commit ("commit") or
    # only those whose lines can count ("eligible", the script).
    "unknown": ("commit", ("commit", "eligible")),
    # What a part holds: what its first line says ("first") or what its command says ("command", the script).
    "holds": ("first", ("first", "command")),
    # "started from a state as required": read from the state before ("state") or from the option alone ("flag").
    "required": ("state", ("state", "flag")),
    # Whether a run by name is searched for entries that its words select and that have no line ("yes", the script).
    "byname_noline": ("no", ("no", "yes")),
    # Whether a run of the whole list is a part for "the part that started first" ("yes") or not ("no", the script).
    "whole_is_part": ("yes", ("yes", "no")),
}

SCRIPT_PROFILE = {
    "stale": "never", "anyway": "apart", "unknown": "eligible", "holds": "command", "required": "flag",
    "byname_noline": "yes", "whole_is_part": "no", "none_listed": "not", "anyway_holds": "no", "versions_hold": "no",
}

FIVE = frozenset(
    {
        "tests/test_node_ids.py::test_two_services_whose_only_configuration_file_is_in_the_first_are_a_configuration_error[sequential]",
        "tests/test_node_ids.py::test_two_services_whose_only_configuration_file_is_in_the_first_are_a_configuration_error[parallel]",
        "tests/test_node_ids.py::test_file_that_lf_skips_counts[sequential]",
        "tests/test_node_ids.py::test_file_that_lf_skips_counts[parallel]",
        "tests/test_registration.py::test_plugin_can_be_blocked_by_its_name",
    }
)

STAMP = re.compile(r"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ)(?: (.*))?", re.S)
HEADER = re.compile(r"tests/mutation_part\.py, (a part|a state alone): (.*)", re.S)
FIRST = re.compile(r"part (\d+)/(\d+): entries (\d+) to (\d+) of the (\d+) selected")
CONTROL_OK = re.compile(r"ok        control \(no change\): (\S+) tests passed")
CONTROL_FAILED = "FAILED    control (no change): the tests do not pass as they are"
ENTRY = (
    ("killed", re.compile(r"killed    (.+): tests failed: (\d+)", re.S)),
    ("SURVIVED", re.compile(r"SURVIVED  (.+): all tests passed", re.S)),
    ("STALE", re.compile(r"STALE     (.+): the text stands (\d+) times in (\S+)", re.S)),
    ("BROKEN", re.compile(r"BROKEN    (.+): pytest ended with exit code (-?\d+) and no test result", re.S)),
)
COUNTS = re.compile(r"(\d+) killed, (\d+) SURVIVED, (\d+) STALE, (\d+) BROKEN")
VERDICT_WORDS = ("ok", "FAILED", "killed", "SURVIVED", "STALE", "BROKEN")
VARIABLES = (
    "variables taken out of the environment: ",
    "variables of the list that are set in the environment of this command: ",
)


class Unreadable(Exception):
    """The reader cannot do its work: exit code 2."""


def seconds(stamp: str) -> int:
    try:
        return calendar.timegm(time.strptime(stamp, "%Y-%m-%dT%H:%M:%SZ"))
    except ValueError as error:
        raise Unreadable(f"a time that is none: {stamp}") from error


@dataclass
class State:
    label: str
    time: int
    complete: bool = False
    commit: str = ""
    status: list[str] = field(default_factory=list)  # empty when the tree is clean
    python: str = ""  # the whole line: path and version
    pip: list[str] = field(default_factory=list)
    anyway: bool | None = None
    files: list[str] = field(default_factory=list)
    directories: list[str] = field(default_factory=list)
    processes: list[str] = field(default_factory=list)
    missing: str = ""

    @property
    def version(self) -> str:
        return self.python.split()[-1] if self.python.split() else ""


def parse_state(label: str, moment: int, rest: list[str]) -> State:
    """The state from the lines that continue the line ``state LABEL`` (their four spaces taken off)."""
    state = State(label, moment)
    lines = list(rest)

    def take(prefix: str) -> str | None:
        if lines and lines[0].startswith(prefix):
            return lines.pop(0)[len(prefix) :]
        return None

    def until(*prefixes: str) -> list[str]:
        block = []
        while lines and not lines[0].startswith(prefixes):
            block.append(lines.pop(0))
        return block

    def need(value: str | None, what: str) -> str:
        if value is None:
            raise KeyError(what)
        return value

    try:
        state.commit = need(take("commit: "), "commit")
        status = need(take("git status --porcelain --untracked-files=all: "), "git status")
        if status == "empty":
            state.status = []
        elif status == "NOT EMPTY":
            state.status = until("python: ") or ["(NOT EMPTY, and no line follows)"]
        else:
            raise KeyError("git status: neither empty nor NOT EMPTY")
        state.python = need(take("python: "), "python")
        need(take("python -m pip list:"), "pip list")
        state.pip = until(*VARIABLES)
        if take(VARIABLES[0]) is None:
            need(take(VARIABLES[1]), "variables")
        take("niceness: ")
        anyway = take("started with --start-anyway: ")
        if anyway is not None:
            if anyway == "no":
                state.anyway = False
            elif anyway.startswith("yes"):
                state.anyway = True
            else:
                raise KeyError("started with --start-anyway: neither yes nor no")
        need(take("temporary directory: "), "temporary directory")
        files = need(take("files that pytest would read as its configuration, there and above: "), "files")
        state.files = [] if files == "none" else files.split(", ")
        need(take("df -h "), "df")
        until("out-of-memory kills (oom_kill in /proc/vmstat): ")
        need(take("out-of-memory kills (oom_kill in /proc/vmstat): "), "out-of-memory kills")
        directories = need(take("directories of a check in the temporary directory: "), "directories")
        state.directories = [] if directories == "none" else directories.split(", ")
        processes = need(take("processes of a check, of its runs or of tests/mutation_part.py: "), "processes")
        if processes == "none":
            state.processes = []
            if lines:
                raise KeyError("lines after the processes 'none'")
        else:
            state.processes = [processes, *lines] if processes else list(lines)
            if not state.processes:
                raise KeyError("processes: neither none nor a list")
        state.complete = True
    except KeyError as error:
        state.missing = str(error.args[0])
    return state


@dataclass
class Line:
    """A line of the control or of an entry, with what belongs to it."""

    time: int
    stamp: str
    verdict: str  # ok, FAILED, killed, SURVIVED, STALE, BROKEN
    name: str  # "" for the control
    text: str
    number: str = ""  # of the control ("?" or digits) or of the failing tests
    listed: list[str] = field(default_factory=list)
    more: bool = False
    this_run: str | None = None
    samples_files: list[str] = field(default_factory=list)  # the files that the samples of its run show
    position: int = 0
    run: "Run | None" = None
    reasons: list[str] = field(default_factory=list)  # why it does not count
    meets: bool = False  # the rule of the five tests

    @property
    def marked(self) -> bool:
        return self.this_run is not None and "; DOES NOT COUNT: " in self.this_run

    @property
    def marked_for_file(self) -> bool:
        if self.this_run is None:
            return False
        shown = self.this_run.split("; DOES NOT COUNT: ")[0].rsplit("configuration files: ", 1)[-1]
        reasons = self.this_run.split("; DOES NOT COUNT: ", 1)[1] if self.marked else ""
        return shown != "none" or "a file that pytest would read" in reasons


@dataclass
class Run:
    record: str
    index: int  # in its record, from 0
    stamp: str
    start: int
    form: str  # "a part" or "a state alone"
    command_line: str
    arguments: list[str] | None = None  # of the check, None for a state alone
    label: str | None = None  # of a state alone
    before: State | None = None
    after: State | None = None
    after_from: str = ""  # "", "own" or "--state"
    refused: str | None = None
    although: str | None = None
    command: str | None = None
    first: tuple[int, int, int, int, int] | None = None
    first_text: str | None = None
    control: Line | None = None
    lines: list[Line] = field(default_factory=list)
    cut_off: int | None = None
    exit_code: int | None = None
    counts_line: str | None = None
    other: list[str] = field(default_factory=list)  # lines of the check that are none of the above
    anomalies: list[str] = field(default_factory=list)
    gives_state_to: "Run | None" = None
    # filled in by the judgement
    kind: str = ""
    words: list[str] = field(default_factory=list)
    part: tuple[int, int] | None = None
    part_refused: bool = False
    holds: tuple[int, int] | None = None  # entries, from 1, both included
    versions: str = ""  # check, 3.8.0, other
    own: bool = False
    void: list[str] = field(default_factory=list)  # why no line of it counts
    last: int = 0

    @property
    def is_check(self) -> bool:
        """Whether the run started a check."""
        return self.form == "a part" and self.refused is None and self.command is not None

    def where(self) -> str:
        return f"{Path(self.record).name}#{self.index + 1} ({self.stamp})"


def read_record(path: str, choices: dict[str, str]) -> list[Run]:
    try:
        data = Path(path).read_bytes()
    except OSError as error:
        raise Unreadable(f"{path}: {error}") from error
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as error:
        raise Unreadable(f"{path}: not UTF-8: {error}") from error
    if not text:
        if choices["empty"] == "none":
            return []
        raise Unreadable(f"{path}: empty, so no record")
    if not text.endswith("\n"):
        raise Unreadable(f"{path}: the last line has no end, so it was cut")
    items: list[tuple[int, str, str, list[str]]] = []
    for number, raw in enumerate(text[:-1].split("\n"), 1):
        found = STAMP.fullmatch(raw)
        if found is not None:
            items.append((number, found[1], found[2] or "", []))
        elif raw.startswith("    ") and items and items[-1][2].startswith("state "):
            items[-1][3].append(raw[4:])
        else:
            raise Unreadable(f"{path}, line {number}: neither a line with its time nor a line of a state")
    runs: list[Run] = []
    bodies: list[list[tuple[int, str, str, list[str]]]] = []
    for item in items:
        found = HEADER.fullmatch(item[2])
        if found is not None:
            runs.append(Run(path, len(runs), item[1], seconds(item[1]), found[1], found[2]))
            bodies.append([])
        elif not runs:
            raise Unreadable(f"{path}, line {item[0]}: the record does not begin with the command line of the script")
        else:
            bodies[-1].append(item)
    for run, body in zip(runs, bodies):
        _read_run(run, body)
    return runs


def _check_arguments(arguments: list[str]) -> tuple[tuple[int, int] | None, list[str], bool]:
    """As tests/mutation_check.py reads them: the part, the words, and whether it refuses the --part."""
    part, words, refused = None, [], False
    rest = iter(arguments)
    for argument in rest:
        if argument != "--part":
            words.append(argument)
            continue
        value = next(rest, "")
        found = re.fullmatch(r"(\d+)/(\d+)", value)
        if found is None or not 1 <= int(found[1]) <= int(found[2]):
            refused = True
            break
        part = int(found[1]), int(found[2])
    return part, words, refused


def _read_run(run: Run, body: list[tuple[int, str, str, list[str]]]) -> None:
    try:
        argv = shlex.split(run.command_line)
    except ValueError as error:
        raise Unreadable(f"{run.where()}: the command line cannot be split: {error}") from error
    if len(argv) < 3:
        raise Unreadable(f"{run.where()}: the command line names no record")
    rest = argv[3:]
    if run.form == "a state alone":
        if rest[:1] != ["--state"] or len(rest) != 2:
            raise Unreadable(f"{run.where()}: a state alone without --state LABEL")
        run.label = rest[1]
    else:
        if "--" not in rest:
            raise Unreadable(f"{run.where()}: a part without -- in its command line")
        run.arguments = rest[rest.index("--") + 1 :]
    position = 0
    if body and body[0][2].startswith("state ") and body[0][3]:
        number, stamp, text, continued = body[0]
        run.before = parse_state(text[6:], seconds(stamp), continued)
        position = 1
    if run.form == "a state alone":
        if run.before is None:
            run.anomalies.append("a state alone without its state")
        elif run.before.label != run.label and "\n" not in (run.label or ""):
            run.anomalies.append(f"the state is labelled {run.before.label!r}, the command says {run.label!r}")
        if body[position:]:
            run.anomalies.append(f"{len(body) - position} lines after the state of a state alone")
        return
    if run.before is not None and run.before.label != "before":
        run.anomalies.append(f"the first state of a part is labelled {run.before.label!r}")
    last: Line | None = None  # the line of the control or of an entry that the next lines belong to
    listing = False  # the failing tests of the line "killed" may follow
    output = False  # what follows is the output of pytest
    pending_files: list[str] = []  # the files of the samples since the sample at the line before
    carried: list[str] = []
    for number, stamp, text, continued in body[position:]:
        run.last = seconds(stamp)
        if text.startswith("state ") and continued:
            if run.after is not None:
                run.anomalies.append("more than one state after")
            run.after = parse_state(text[6:], seconds(stamp), continued)
            run.after_from = "own"
            if run.after.label not in ("after", "after the part was cut off"):
                run.anomalies.append(f"a state labelled {run.after.label!r} inside a part")
            continue
        if continued:
            raise Unreadable(f"{run.record}, line {number}: lines of a state after a line that begins no state")
        if text.startswith("start refused, exit code 2: "):
            run.refused = text[len("start refused, exit code 2: ") :]
            continue
        if text.startswith("started with --start-anyway although: "):
            run.although = text[len("started with --start-anyway although: ") :]
            continue
        if text.startswith("command: "):
            if run.command is not None:
                run.anomalies.append("more than one command")
            run.command = text[9:]
            continue
        if text.startswith("sample: "):
            shown = text.rsplit("configuration files: ", 1)[-1] if "configuration files: " in text else "?"
            files = [] if shown == "none" else shown.split(", ")
            pending_files += files
            if last is not None and last.this_run is None and not last.samples_files_closed:  # type: ignore[attr-defined]
                # The first sample after a line is the one taken at it: it ends the run of that line and
                # begins the next.
                last.samples_files += files
                last.samples_files_closed = True  # type: ignore[attr-defined]
                carried = list(files)
                pending_files = list(files)
            continue
        if text.startswith("this run: "):
            if last is None or last.this_run is not None:
                run.anomalies.append(f"line {number}: a 'this run' line that belongs to no line")
            else:
                last.this_run = text[10:]
            continue
        found = re.fullmatch(r"cut off by signal (\d+)", text)
        if found is not None:
            run.cut_off = int(found[1])
            continue
        found = re.fullmatch(r"exit code: (-?\d+)", text)
        if found is not None and (run.exit_code is None):
            run.exit_code = int(found[1])
            continue
        if run.command is None:
            run.anomalies.append(f"line {number}: a line before the command: {text[:60]!r}")
            continue
        # A line of the check.
        if listing and text.startswith(" " * 12) and last is not None:
            if text.strip() == "...":
                last.more = True
            else:
                last.listed.append(text[12:])
            continue
        listing = False
        if output:
            run.other.append(text)
            continue
        found = FIRST.fullmatch(text)
        if found is not None and run.control is None and run.first is None:
            run.first = tuple(int(group) for group in found.groups())  # type: ignore[assignment]
            run.first_text = text
            continue
        found = CONTROL_OK.fullmatch(text)
        if found is not None or text == CONTROL_FAILED:
            if run.control is not None:
                run.anomalies.append(f"line {number}: a second line of the control")
                continue
            last = Line(seconds(stamp), stamp, "ok" if found else "FAILED", "", text, found[1] if found else "", run=run)
            last.samples_files = list(pending_files)
            last.samples_files_closed = False  # type: ignore[attr-defined]
            pending_files = []
            run.control = last
            output = found is None  # after a control that failed, the check prints pytest's output and ends
            continue
        for verdict, pattern in ENTRY:
            found = pattern.fullmatch(text)
            if found is not None:
                break
        if found is not None:
            if run.control is None:
                run.anomalies.append(f"line {number}: a line of an entry before the control")
            last = Line(
                seconds(stamp), stamp, verdict, found[1], text, found[2] if verdict == "killed" else "",
                position=len(run.lines), run=run,
            )
            last.samples_files = list(pending_files)
            last.samples_files_closed = False  # type: ignore[attr-defined]
            pending_files = []
            run.lines.append(last)
            listing = verdict == "killed"
            continue
        if COUNTS.fullmatch(text) and run.counts_line is None:
            run.counts_line = text
            continue
        after_broken = bool(run.lines) and run.lines[-1].verdict == "BROKEN"
        if text[:9].strip() in VERDICT_WORDS and text[9:10] == " " and not after_broken:
            raise Unreadable(f"{run.record}, line {number}: a line of a verdict that cannot be read: {text[:80]!r}")
        run.other.append(text)
    del carried


@dataclass
class Result:
    exit_code: int = 2
    error: str = ""
    head: str = ""
    names: list[str] = field(default_factory=list)
    runs: list[Run] = field(default_factory=list)
    measure: Run | None = None
    no_part: bool = False
    verdicts: dict[str, str | None] = field(default_factory=dict)
    lines: dict[str, list[Line]] = field(default_factory=dict)
    reported: dict[str, str] = field(default_factory=dict)
    again: dict[str, list[str]] = field(default_factory=dict)
    with_report: list[str] = field(default_factory=list)
    without_report: list[str] = field(default_factory=list)
    missing: list[int] = field(default_factory=list)
    twice: list[str] = field(default_factory=list)
    unknown: list[str] = field(default_factory=list)
    apart_commit: list[Run] = field(default_factory=list)
    apart_380: list[Run] = field(default_factory=list)
    anomalies: list[str] = field(default_factory=list)


def load_list(repo: Path) -> tuple[list[str], str]:
    spec = importlib.util.spec_from_file_location("mutation_check_of_the_checkout", repo / "tests" / "mutation_check.py")
    if spec is None or spec.loader is None:
        raise Unreadable(f"no tests/mutation_check.py in {repo}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    try:
        spec.loader.exec_module(module)
    except Exception as error:  # noqa: BLE001
        raise Unreadable(f"the list cannot be read: {error}") from error
    done = subprocess.run(["git", "rev-parse", "HEAD"], cwd=repo, capture_output=True, text=True)
    if done.returncode != 0:
        raise Unreadable(f"the commit of the checkout cannot be read: {done.stderr.strip()}")
    return [mutation.name for mutation in module.MUTATIONS], done.stdout.strip()


def pip_rows(pip: list[str]) -> list[tuple[str, ...]]:
    return [tuple(line.split()) for line in pip]


def versions_of(run: Run, measure: Run) -> str:
    """check, 3.8.0 or other: the Python and the pip list of the state before against those of the measure."""
    if run.before is None or measure.before is None or not run.before.complete or not measure.before.complete:
        return "other"
    if run.before.version != measure.before.version:
        return "other"
    if run.before.pip == measure.before.pip:
        return "check"
    mine, theirs = pip_rows(run.before.pip), pip_rows(measure.before.pip)
    if len(mine) != len(theirs):
        return "other"
    different = [(a, b) for a, b in zip(mine, theirs) if a != b]
    if not different:
        return "check"  # the columns differ in width only
    if len(different) == 1:
        a, b = different[0]
        if a[:1] == ("pytest-xdist",) and b[:1] == ("pytest-xdist",) and a[1:2] == ("3.8.0",) and a[2:] == b[2:]:
            return "3.8.0"
    return "other"


def judge(records: list[str], repo: Path, tests: int, choices: dict[str, str] | None = None) -> Result:
    choices = {key: default for key, (default, _others) in CHOICES.items()} | (choices or {})
    result = Result()
    try:
        result.names, result.head = load_list(repo)
        runs: list[Run] = []
        for record in records:
            runs += read_record(record, choices)
        _judge(result, runs, tests, choices)
    except Unreadable as error:
        result.exit_code, result.error = 2, str(error)
    return result


def _judge(result: Result, runs: list[Run], tests: int, choices: dict[str, str]) -> None:
    names = result.names
    count = len(names)
    number_of = {name: index + 1 for index, name in enumerate(names)}
    # The same run given twice.
    seen: dict[tuple[str, str], Run] = {}
    for run in runs:
        key = (run.stamp, run.command_line)
        if key in seen:
            raise Unreadable(f"the same run is given twice: {seen[key].where()} and {run.where()}")
        seen[key] = run
    # A state alone gives the run before it, in its record, the state after that it lacks.
    by_record: dict[str, list[Run]] = {}
    for run in runs:
        by_record.setdefault(run.record, []).append(run)
    for group in by_record.values():
        for earlier, later in zip(group, group[1:]):
            if (
                later.form == "a state alone" and later.before is not None
                and earlier.form == "a part" and earlier.refused is None and earlier.after is None
                and earlier.before is not None
            ):
                earlier.after, earlier.after_from, later.gives_state_to = later.before, "--state", earlier
    runs = sorted(runs, key=lambda run: run.start)  # stable: runs of one second stay in the order given
    result.runs = runs
    # What each run is.
    for run in runs:
        result.anomalies += [f"{run.where()}: {text}" for text in run.anomalies]
        if run.form == "a state alone":
            run.kind = "a state alone"
            continue
        assert run.arguments is not None
        run.part, run.words, run.part_refused = _check_arguments(run.arguments)
        if run.command is not None:
            try:
                given = shlex.split(run.command)[2:]
            except ValueError as error:
                raise Unreadable(f"{run.where()}: the command cannot be split: {error}") from error
            if given != run.arguments:
                result.anomalies.append(f"{run.where()}: the command of the check has other arguments than the script got")
        what = (
            "a run by name" if run.words
            else f"a part {run.part[0]}/{run.part[1]} of the whole list" if run.part
            else "a run of the whole list"
        )
        if run.refused is not None:
            run.kind = f"a start that was refused ({what})"
        elif run.before is not None and run.before.anyway:
            run.kind = f"a start with --start-anyway ({what})"
        else:
            run.kind = what
        run.own = run.before is not None and run.before.commit == result.head
    checks = [run for run in runs if run.is_check]
    # The measure of the versions: the part that started first.
    parts = [run for run in checks if not run.words and (run.part is not None or run.part_refused or choices["whole_is_part"] == "yes")]
    if choices["measure"] == "strict":
        parts = [run for run in parts if run.before is not None and not run.before.anyway]
    result.no_part = not parts
    candidates = parts or checks
    result.measure = candidates[0] if candidates else None
    for run in checks:
        run.versions = versions_of(run, result.measure) if result.measure is not None else "other"
    # What each run holds, and why no line of it counts.
    for run in checks:
        if not run.words and not run.part_refused:
            if run.part is None:
                run.holds = (1, count)
            elif choices["holds"] == "command":
                k, n = run.part
                run.holds = ((k - 1) * count // n + 1, k * count // n)
                if run.holds[0] > run.holds[1]:
                    run.holds = None
            elif run.first is not None:
                k, n, first, last, selected = run.first
                expected = ((k - 1) * count // n + 1, k * count // n)
                if (k, n) != run.part or selected != count or (first, last) != expected:
                    result.anomalies.append(
                        f"{run.where()}: its first line, {run.first_text!r}, is not that of part "
                        f"{run.part[0]}/{run.part[1]} of {count} entries"
                    )
                else:
                    run.holds = (first, last)
        before, after = run.before, run.after
        if before is None or not before.complete:
            run.void.append("no state before that can be read")
        else:
            if before.anyway:
                run.void.append("started with --start-anyway")
            hindrances = [
                text for text, holds in (
                    ("the tree was not clean", before.status), ("a file of the eight names", before.files),
                    ("a directory of a check", before.directories), ("a process of a check", before.processes),
                ) if holds
            ]
            if hindrances and choices["required"] == "state" and not before.anyway:
                run.void.append("the state before was not as required: " + ", ".join(hindrances))
        if run.versions == "3.8.0":
            run.void.append("a run with pytest-xdist 3.8.0: listed apart")
        elif run.versions != "check":
            run.void.append("neither the versions of the part that started first nor pytest-xdist 3.8.0 alone")
        if not run.own:
            run.void.append("a run of another commit than the checkout's: listed apart")
        if run.control is None:
            run.void.append("no control")
        elif run.control.verdict == "FAILED":
            run.void.append("the control failed")
        elif run.control.number != str(tests) and run.own:
            run.void.append(f"the control gives {run.control.number} tests, not {tests}")
        if after is None:
            run.void.append("no state after (the --state form writes it)")
        elif not after.complete:
            run.void.append(f"a state after that cannot be read ({after.missing})")
        elif before is not None and before.complete:
            differences = [
                text for text, holds in (
                    ("another commit", after.commit != before.commit),
                    ("a tree that is not clean", bool(after.status)),
                    (
                        "another Python",
                        after.python != before.python if choices["python_after"] == "line"
                        else after.version != before.version,
                    ),
                    ("another pip list", after.pip != before.pip),
                ) if holds
            ]
            if differences:
                run.void.append("the state after differs from the state before: " + ", ".join(differences))
    result.apart_commit = [run for run in checks if not run.own]
    result.apart_380 = [run for run in checks if run.versions == "3.8.0"]
    # The lines of each entry.
    sequence = {id(run): index for index, run in enumerate(runs)}

    def before_anyway(run: Run) -> bool:
        return run.before is not None and bool(run.before.anyway)

    def order(line: Line) -> tuple[int, int, int]:
        assert line.run is not None
        return (line.time, sequence[id(line.run)], line.position)

    every: dict[str, list[Line]] = {}
    for run in checks:
        for line in run.lines:
            every.setdefault(line.name, []).append(line)
            eligible = run.own and run.versions == "check" and not (before_anyway(run) and choices["anyway"] == "apart")
            if line.name not in number_of and (eligible if choices["unknown"] == "eligible" else run.own):
                result.unknown.append(f"{run.where()}: {line.text}")
            if run.holds is not None and line.name in number_of and not run.holds[0] <= number_of[line.name] <= run.holds[1]:
                result.anomalies.append(f"{run.where()}: a line of entry {number_of[line.name]}, which the run does not hold")
        if len({line.name for line in run.lines}) != len(run.lines):
            result.anomalies.append(f"{run.where()}: an entry has two lines in one run")
    for name in [*names, *(name for name in every if name not in number_of)]:
        lines = sorted(every.get(name, []), key=order)
        for line in lines:
            assert line.run is not None
            listed_all = all(test in FIVE for test in line.listed)
            line.meets = (
                line.verdict == "killed" and line.number.isdigit() and int(line.number) <= 5 and listed_all
                and (bool(line.listed) or choices["none_listed"] == "meets")
            )
            line.reasons = list(line.run.void)
            file_shown = line.marked_for_file or bool(line.samples_files)
            if line.verdict == "STALE" and choices["stale"] == "never":
                line.reasons.append("STALE")
            if line.verdict == "SURVIVED":
                if file_shown:
                    line.reasons.append("a sample of its run shows a file of the eight names")
            elif line.this_run is None:
                line.reasons.append("no 'this run' line")
            elif line.marked:
                line.reasons.append("its run is marked: " + line.this_run.split("; DOES NOT COUNT: ", 1)[1])
        apart = [
            line for line in lines
            if line.run is not None and (
                not line.run.own or line.run.versions != "check"
                or (before_anyway(line.run) and choices["anyway"] == "apart")
            )
        ]
        mine = [line for line in lines if line not in apart]
        pool = {"own": mine, "all": lines, "counting": [line for line in mine if not line.reasons]}[choices["pool"]]
        meeting = [line for line in pool if line.meets]
        for index, line in enumerate(meeting):
            line.reasons.append(
                "the rule of the five tests sends it back" if index == 0
                else "a later line that meets the rule of the five tests: it does not count by itself"
            )
        counting = [line for line in mine if not line.reasons]
        if name not in number_of:
            continue
        result.lines[name] = lines
        verdicts = sorted({line.verdict for line in counting})
        second = [line for line in meeting[1:] if line in mine]
        if second:
            result.verdicts[name] = None
            result.reported[name] = "a second line meets the rule of the five tests"
        elif not counting:
            result.verdicts[name] = None
        elif len(verdicts) == 1:
            result.verdicts[name] = verdicts[0]
        else:
            result.verdicts[name] = None
            result.reported[name] = "its lines that count differ: " + ", ".join(
                f"{line.verdict} at {line.stamp}" for line in counting
            )
        # To run again by name.
        again: list[str] = []

        def later_counting(moment: tuple[int, int, int]) -> bool:
            return any(order(line) > moment for line in counting)

        for line in mine:
            if line.verdict in ("SURVIVED", "BROKEN") and not later_counting(order(line)):
                again.append(f"a line {line.verdict} ({line.run.where()})")  # type: ignore[union-attr]
            own_reasons = [reason for reason in line.reasons if reason.startswith(("no 'this run'", "its run is marked", "a sample of its run"))]
            if own_reasons and not later_counting(order(line)):
                again.append(f"its line does not count: {own_reasons[0]} ({line.run.where()})")  # type: ignore[union-attr]
        if meeting and meeting[0] in mine:
            first = meeting[0]
            if not any(order(line) > order(first) for line in mine):
                again.append(f"the rule of the five tests sends its line back ({first.run.where()})")  # type: ignore[union-attr]
        for run in checks:
            if run in result.apart_commit or run.versions != "check":
                continue
            if before_anyway(run) and choices["anyway"] == "apart":
                continue
            if run.control is None or run.control.verdict == "FAILED":
                continue  # the part runs again (to be dealt with): its entries are not named one by one
            if run.words:
                selected = [n for n, each in enumerate(names, 1) if any(word in each for word in run.words)]
                if run.part is not None:
                    selected = selected[(run.part[0] - 1) * len(selected) // run.part[1] : run.part[0] * len(selected) // run.part[1]]
                held = choices["byname_noline"] == "yes" and not run.part_refused and number_of[name] in selected
            else:
                held = run.holds is not None and run.holds[0] <= number_of[name] <= run.holds[1]
            if held and all(line.name != name for line in run.lines):
                cleared = (
                    any(line.time > run.start or (line.time == run.start and line.run is not run) for line in counting)
                    if choices["noline"] == "later" else bool(counting)
                )
                if not cleared:
                    again.append(f"no line in {run.kind} ({run.where()})")
        if again:
            result.again[name] = again
    # Over all records: what the runs without words hold.
    holders: dict[int, list[Run]] = {}
    for run in checks:
        if run.holds is None or not run.own:
            continue
        if run.before is not None and run.before.anyway and choices["anyway_holds"] == "no":
            continue
        if run.versions != "check" and choices["versions_hold"] == "no":
            continue
        for number in range(run.holds[0], run.holds[1] + 1):
            holders.setdefault(number, []).append(run)
    result.missing = [number for number in range(1, count + 1) if number not in holders]
    pairs: dict[tuple[int, int], list[int]] = {}
    for number, held in sorted(holders.items()):
        for index, one in enumerate(held):
            for other in held[index + 1 :]:
                pairs.setdefault((sequence[id(one)], sequence[id(other)]), []).append(number)
    for (one, other), numbers in pairs.items():
        result.twice.append(f"{runs[one].where()} and {runs[other].where()} both hold entries {numbers[0]} to {numbers[-1]}")
    # To be dealt with before the next part starts.
    for run in checks:
        where = run.where()
        if any(line.verdict == "STALE" for line in run.lines):
            result.with_report.append(f"{where}: a line STALE")
        differs = next((r for r in run.void if r.startswith(("the state after differs", "a state after that cannot"))), None)
        if differs is not None and not (
            # A tree that was not clean before and is the same after does not differ (the run was started with
            # --start-anyway and counts for nothing in any case).
            differs == "the state after differs from the state before: a tree that is not clean"
            and run.before is not None and run.after is not None and run.before.status == run.after.status
        ):
            result.with_report.append(f"{where}: {differs}")
        if run.after is not None and run.after.processes:
            result.with_report.append(f"{where}: a process of a check in the state after")
        if run.versions == "other":
            result.with_report.append(f"{where}: neither the versions of the part that started first nor pytest-xdist 3.8.0 alone")
        if run.control is not None and (run.control.verdict == "FAILED" or (run.control.number != str(tests) and run.own)):
            again_later = any(
                other.start > run.start and other is not run and other.is_check
                and (other.part, other.words) == (run.part, run.words)
                for other in checks
            )
            if not again_later:
                result.without_report.append(f"{where}: the control: {run.control.text}")
        if run.after is None:
            result.without_report.append(f"{where}: no state after: run the --state form")
    states = [
        (run, state, which)
        for run in runs
        for state, which in (
            (run.before if run.gives_state_to is None else None, "before" if run.form == "a part" else "alone"),
            (run.after, "after"),
        )
        if state is not None
    ]
    for run, state, which in states:
        own_directory = (
            which == "after" and run.form == "a part" and run.before is not None
            and len(set(state.directories) - set(run.before.directories)) == 1
            and (run.cut_off is not None or run.exit_code is None)
        )
        for kind, things in (("a file of the eight names", state.files), ("a directory of a check", state.directories)):
            for thing in things:
                later_clean = any(
                    other.before is not None and other.before.time > state.time and thing not in getattr(other.before, "files" if kind.startswith("a file") else "directories")
                    for other in runs if other.form == "a part"
                )
                if not later_clean:
                    note = " (the part's own, to remove)" if own_directory and kind.startswith("a dir") and thing not in run.before.directories else ""  # type: ignore[union-attr]
                    result.without_report.append(f"{run.where()}: the state {which} shows {kind}: {thing}{note}")
        if state.status and which == "before":
            later_clean = any(
                other.before is not None and other.before.time > state.time and not other.before.status
                for other in runs if other.form == "a part"
            )
            if not later_clean:
                result.without_report.append(f"{run.where()}: the state before shows a tree that is not clean")
    # The exit code.
    complete = not result.missing
    killed = all(result.verdicts.get(name) == "killed" for name in names)
    result.exit_code = 0 if complete and killed and not result.again and not result.unknown else 1


def show(result: Result, tests: int) -> str:
    out: list[str] = []
    say = out.append
    if result.error:
        return f"cannot read: {result.error}\nexit code 2"
    names = result.names
    number_of = {name: index + 1 for index, name in enumerate(names)}
    say(f"the checkout: {result.head[:12]}, {len(names)} entries, {tests} tests")
    if result.measure is None:
        say("no run that started a check")
    else:
        say(("no part among the records: " if result.no_part else "") + f"the measure of the versions: {result.measure.where()}")
    for run in result.runs:
        say(f"== {run.where()}: {run.kind}")
        if run.form == "a state alone":
            if run.gives_state_to is not None:
                say(f"   gives its state to {run.gives_state_to.where()}")
            if run.before is not None:
                say(f"   commit {run.before.commit[:12]}, {run.before.python}, complete: {run.before.complete}")
            continue
        before, after = run.before, run.after
        if before is not None:
            say(f"   commit {before.commit[:12]} ({'the checkout' if run.own else 'ANOTHER'}), {before.python}, versions: {run.versions or '-'}")
            wrong = [t for t, h in (("tree not clean", before.status), (f"files {before.files}", before.files), (f"directories {before.directories}", before.directories), (f"processes {len(before.processes)}", before.processes)) if h]
            if wrong:
                say("   the state before shows: " + "; ".join(wrong))
        if run.refused is not None:
            say(f"   refused: {run.refused}")
            continue
        say(f"   first line: {run.first_text}; holds: {run.holds}")
        say(f"   control: {run.control.text if run.control else None}" + (" [MARKED]" if run.control and run.control.marked else ""))
        end = [f"exit code {run.exit_code}" if run.exit_code is not None else "no exit code"]
        if run.cut_off is not None:
            end.append(f"cut off by signal {run.cut_off}")
        end.append("no state after" if after is None else f"state after from {run.after_from}")
        say("   ended: " + ", ".join(end))
        if after is not None:
            wrong = [t for t, h in ((f"files {after.files}", after.files), (f"directories {after.directories}", after.directories), (f"processes {len(after.processes)}", after.processes)) if h]
            if wrong:
                say("   the state after shows: " + "; ".join(wrong))
        if run.void:
            say("   NO LINE COUNTS: " + "; ".join(run.void))
        for line in run.lines:
            number = number_of.get(line.name, "?")
            say(f"   {line.stamp} {line.verdict:9} {number:>3} {line.name[:60]}: " + ("counts" if not line.reasons else "does not count: " + "; ".join(r for r in line.reasons if r not in run.void) if any(r not in run.void for r in line.reasons) else "does not count (the run)"))
    say("== to be dealt with, with a report to the user")
    out.extend(f"   {text}" for text in result.with_report or ["nothing"])
    say("== to be dealt with, without one")
    out.extend(f"   {text}" for text in result.without_report or ["nothing"])
    say("== to run again by name")
    for name, rules in result.again.items():
        say(f"   {number_of[name]:>3} {name}: " + "; ".join(rules))
    if not result.again:
        say("   nothing")
    say("== over all records")
    say("   entries that no run without words holds: " + (_ranges(result.missing) or "none"))
    out.extend(f"   {text}" for text in result.twice)
    out.extend(f"   a name that the list lacks: {text}" for text in result.unknown)
    tally: dict[str, int] = {}
    for name in names:
        tally[str(result.verdicts.get(name))] = tally.get(str(result.verdicts.get(name)), 0) + 1
    say("   verdicts: " + ", ".join(f"{count} {verdict}" for verdict, count in sorted(tally.items())))
    for name in names:
        verdict = result.verdicts.get(name)
        if verdict != "killed" and (result.lines.get(name) or name in result.reported):
            say(f"   {number_of[name]:>3} {name}: {verdict or 'no verdict'}" + (f" (REPORTED: {result.reported[name]})" if name in result.reported else ""))
    if result.apart_commit:
        say("== runs of another commit, listed apart: " + ", ".join(run.where() for run in result.apart_commit))
    if result.apart_380:
        say("== runs with pytest-xdist 3.8.0, listed apart: " + ", ".join(run.where() for run in result.apart_380))
    if result.anomalies:
        say("== anomalies")
        out.extend(f"   {text}" for text in result.anomalies)
    say(f"exit code {result.exit_code}")
    return "\n".join(out)


def _ranges(numbers: list[int]) -> str:
    pieces: list[str] = []
    for number in numbers:
        if pieces and pieces[-1][1] == number - 1:
            pieces[-1][1] = number  # type: ignore[index]
        else:
            pieces.append([number, number])  # type: ignore[arg-type]
    return ", ".join(str(a) if a == b else f"{a} to {b}" for a, b in pieces)  # type: ignore[misc]


def summary(result: Result) -> dict:
    """What the differential test compares."""
    names = result.names
    return {
        "exit": result.exit_code,
        "error": result.error,
        "runs": [
            {
                "where": run.where(), "kind": run.kind, "own": run.own, "versions": run.versions,
                "void": run.void, "holds": run.holds,
                "control": run.control.text if run.control else None,
                "lines": [[line.verdict, line.name, not line.reasons, line.reasons] for line in run.lines],
            }
            for run in result.runs
        ],
        "verdicts": {name: result.verdicts.get(name) for name in names},
        "tally": {
            str(verdict): sum(1 for name in names if result.verdicts.get(name) == verdict)
            for verdict in {result.verdicts.get(name) for name in names}
        },
        "reported": result.reported,
        "again": result.again,
        "with_report": result.with_report,
        "without_report": result.without_report,
        "missing": result.missing,
        "twice": result.twice,
        "unknown": result.unknown,
        "anomalies": result.anomalies,
    }


def main(argv: list[str]) -> int:
    arguments = argv[1:]
    repo: Path | None = None
    tests: int | None = None
    as_json = False
    choices: dict[str, str] = {}
    records: list[str] = []
    try:
        while arguments:
            argument = arguments.pop(0)
            if argument == "--repo":
                repo = Path(arguments.pop(0))
            elif argument == "--tests":
                tests = int(arguments.pop(0))
            elif argument == "--json":
                as_json = True
            elif argument == "--choice":
                key, _, value = arguments.pop(0).partition("=")
                if key not in CHOICES or value not in CHOICES[key][1]:
                    raise ValueError(f"no such choice: {key}={value}")
                choices[key] = value
            else:
                records.append(argument)
        if repo is None or tests is None or not records:
            raise ValueError("--repo CHECKOUT, --tests N and at least one record are needed")
    except (ValueError, IndexError) as error:
        print(f"usage: reader.py --repo CHECKOUT --tests N [--json] [--choice KEY=VALUE] RECORD ...: {error}")
        return 2
    result = judge(records, repo, tests, choices)
    print(json.dumps(summary(result), indent=1) if as_json else show(result, tests))
    return result.exit_code


if __name__ == "__main__":
    sys.exit(main(sys.argv))
