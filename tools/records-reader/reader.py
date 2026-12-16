#!/usr/bin/env python3
"""The reviewer's own reader of the records of tests/mutation_part.py, form 4 (review of 322bc21).

Written in phase 1 of the review of e8d91e0 from the block (ea6c291-followup.txt, section 2, 1.4 to 1.6 for the
format, and the user's decisions 4.1 and 4.2 with the corrections 4.3), from section 6 of the plan at e8d91e0 and
from the format that tests/mutation_part.py of e8d91e0 writes, WITHOUT tests/mutation_records.py; brought in phase 1
of the review of 322bc21, again without reading the script of the records, to the rules of 322bc21: the user's
decisions 4.1 to 4.8 of 2026-12-16 (e8d91e0-followup.txt, section 4) and the corrections 2.5 to 2.8 of that block,
as plan section 6 at 322bc21 states them.  It is the second opinion of the differential test.

    python -B reader.py --repo CHECKOUT --tests N [--json] [--choice KEY=VALUE ...] RECORD ...

CHECKOUT is the checkout whose tests/mutation_check.py holds the list and whose HEAD is the commit of the
check.  The exit code is 0, 1 or 2 as plan line 229 (322bc21) has it.

Where the rules left a choice, the choice is in CHOICES below, with the default that this reader takes and
the other readings, so that a difference from the script can be traced to a reading.  SCRIPT_PROFILE holds the
readings that the script of 322bc21 is found to take (phase 2); diff.py --profile script compares with them.
"""
from __future__ import annotations

import calendar
import importlib.util
import json
import os
import re
import shlex
import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

#: Every place where the rules left a choice: the key, the default, the other readings, and what it decides.
CHOICES = {
    # Which lines can be "the first line of an entry, by time, that meets" the rule of the five tests, and a
    # second line that meets it (never a line of 3.8.0, another pip list or another commit, nor of a run with the
    # option or of a trial):
    #   own       lines of runs of the commit of the check with its versions, not option, not trial
    #   counting  only those lines that would count but for this rule
    "pool": ("own", ("own", "counting")),
    # "the entries of a run without words that have no line there, until they have a line that counts after that
    # run started":   later  a line that counts and is later than the start of that run;  any  any line that counts
    "noline": ("later", ("later", "any")),
    # ... "when its control is ok": ok whatever its number (the plan's words), or ok with the number of the suite.
    "noline_control": ("ok", ("ok", "full")),
    # An empty file (holds no run and the script says so): "none" (no run) or "no" (no record, exit 2).
    "empty": ("none", ("none", "no")),
    # What the state after is compared in for "another Python": the whole line (path and version) or the version.
    "python_after": ("line", ("line", "version")),
    # The measure where no run without words is a candidate (plan line 226: "the run that started its check first,
    # of those with a state before, neither started with the option nor a trial"): "rule", or among all ("any").
    "measure_fallback": ("rule", ("rule", "any")),
    # A line STALE of a run of another commit: only listed (plan line 201 at e8d91e0, block 2.6, the user's decision
    # of 2026-12-15) or it reports its entry ("reports", the letter of ea6c291).
    "stale_other_commit": ("listed", ("listed", "reports")),
    # A line STALE of a run whose commit cannot be read (no state before): it reports its entry ("reports", 4.6, the
    # user's decision of 2026-12-16: read as a run of the commit of the check) or is only listed ("listed", e8d91e0).
    "stale_unknown_commit": ("reports", ("reports", "listed")),
    # An entry whose only lines that count are STALE: no verdict and reported (plan line 201 at e8d91e0: "alone it
    # gives its lines the verdict STALE, with which the entry is reported", and line 227), or the verdict STALE.
    "stale_alone": ("reported", ("reported", "verdict")),
    # Which runs are looked at for a name that the list lacks, among the runs whose commit cannot be read (no state
    # before): looked at ("flag", 4.6) or not ("skip", e8d91e0).
    "unknown_no_state": ("flag", ("flag", "skip")),
    # "the same command line, but for its record" for a run that did not start its check (2.4): the Python, the
    # options before -- and the arguments after it of the first line ("header"); the arguments after -- alone
    # ("arguments", rejected by the user); or the whole command line of the script with its record ("line").
    "same_command": ("header", ("header", "arguments", "line")),
    # Two lines of one entry in the same second (2.3, and 2.5 of the block of e8d91e0): ordered by what the records
    # hold ("content": the start of their runs, their places in their records, the first lines of their runs and last
    # all the lines of their runs as they stand, the implementer's choice) or by the paths ("path", ea6c291), or by
    # what they hold and then the paths ("content-path", e8d91e0).
    "tie": ("content", ("content", "content-path", "path")),
    # A state alone written through docs/design/part_trials.py, which is "the state after of a trial only", after a
    # run that is no trial: passed over ("skip") or it prevents a later state alone from being taken ("block").
    "helper_state": ("skip", ("skip", "block")),
    # Whether a run whose command line names docs/design/part_trials.py is a trial (2.5: every run of the helper):
    # any such line ("any"), only that of its tempdir ("tempdir", ea6c291), or only by its state ("no").
    "trial_by_line": ("any", ("any", "tempdir", "no")),
    # A "this run" line is whole (plan line 222) with the reasons that the script gives: the reason of a file has to
    # name the files of the line, in the script's order ("strict"), or only has to have the form ("form").
    "this_run_files": ("strict", ("strict", "form")),
    # A file that is an output of the script itself (plan line 230: left out, and said so): told by its first line,
    # "checkout: ..." or "cannot read: ..." ("first"), or not told ("no": it is no record).
    "outputs": ("first", ("first", "no")),
    # A line of an entry before the line of the control (only a changed record holds one): a line that does not count
    # ("line") or no line ("drop").
    "before_control": ("line", ("line", "drop")),
    # A line SURVIVED with its "this run" line: a sample of its run shows a file when the "this run" line or one of the
    # samples between it and the line before does ("union"), or when its "this run" line does ("this_run").
    "survived_samples": ("union", ("union", "this_run")),
    # Whether the commit of a state that is none (cut, incomplete or with an answer that was not read) is read for
    # "a run of the commit of the check" (it is none, so by the letter it is not read).
    "none_state_commit": ("unknown", ("unknown", "read")),
    # "until the entry has run again, whatever that line shows" (the rule of the five tests): a later line of a run
    # used in the rules of the commit and versions of the check ("own"), or any later line ("any").
    "ran_again": ("own", ("own", "any")),
    # 4.1 (the user's decision of 2026-12-16): "A control is named until its part has run again with the versions of
    # its run and not with the option, whatever the control of that run shows" (plan line 225): cleared by any run
    # again that started its check ("ran", the rule), or only by one whose control is ok with the number ("good",
    # the rejected alternative and the code of e8d91e0).
    "control_cleared": ("ran", ("ran", "good")),
    # ... and whether that run again must be of the commit of the check (block 2.1: "a later run of the commit of the
    # check"; "own") or of any commit (plan line 225 names no commit; "any").
    "control_cleared_commit": ("any", ("any", "own")),
    # 4.2: a line "tests/mutation_part.py failed" after a refusal line (a refused start that then failed): only its
    # report ("report"; the refusal says what the run is), or also named as a run that did not start its check, since
    # it stands before any command: line ("not-started").
    "refused_failed": ("report", ("report", "not-started")),
    # A line "tests/mutation_part.py failed" after "cut off by signal N" (a changed record only: the run is taken once):
    # after the end of the check ("end": the part is cut off, the failure reported), or before the line of the
    # control, a control that failed ("control").
    "failed_after_cut": ("end", ("end", "control")),
    # "a run by name with 3.8.0 that was cut off until a later run ... has ended with its exit code" (2.7: "a later
    # run", plan line 225 at 322bc21): "later", or "any" (an earlier run that ended clears it as well).
    "x380_later": ("later", ("later", "any")),
    # Whether a run by name with 3.8.0 whose script failed (a line "tests/mutation_part.py failed") reads as cut off
    # for that naming ("yes") or not ("no": it ended by a failure, which is a report or a control that failed).
    "x380_failed": ("no", ("no", "yes")),
    # Two runs, neither of which started its check, in two files (or one file given twice), with the same start,
    # the same command line and lines that are those of the other or their beginning: two runs ("no", the letter:
    # "a run that started its check stands twice") or the same run given twice, exit code 2 ("yes").
    "twice_unstarted": ("no", ("no", "yes")),
    # "With a report to the user: ... a run without a state before" (plan line 225): only for a run that started its
    # check ("check"), or for any run of a part that has no state before ("any").
    "no_before_report": ("check", ("check", "any")),
    # A first line whose command line cannot be split: no record ("no-record", 2.8 (b)) or accepted ("accept").
    "header_unsplittable": ("no-record", ("no-record", "accept")),
    # A first line whose command line has fewer than three words (the implementer's widening of 2.8 (b), plan line 223
    # at 322bc21): no record ("no-record") or read as the other rules read it ("accept").
    "header_short": ("no-record", ("no-record", "accept")),
    # How the files hidden from git status in the checkout are looked for (4.4, the user's decision of 2026-12-16):
    # with --directory, a directory that git names as one entry counting as a whole ("directory"), or each ignored
    # file ("files", the rule as it stood before 4.4).
    "hidden_way": ("directory", ("directory", "files")),
    # The line of a signal after the end of the check names its exit code, 128 + N: only that form is a line of the
    # script ("strict", 2.8 (a)), or any number ("any").
    "late_number": ("strict", ("strict", "any")),
    # A control missing because the check ended with an exit code before it, of a run that selects no entry (a --part
    # that the check refuses, an empty part, words that select nothing): not named ("skip", 4.7), or named as a
    # control that failed ("name", the approved sentence before 4.7).
    "control_noentry": ("skip", ("skip", "name")),
    # A control that failed of a run of another commit: named ("any", the letter) or only those of the commit of the
    # check ("own").
    "control_own": ("any", ("any", "own")),
    # A run without a state before (4.8): reported, and nothing more named but the reports of its failure lines and
    # of its lines STALE, and what its state after and its samples show ("yes"); or the rest named as for any run
    # ("no", the approved sentence before 4.8).
    "no_before_stop": ("yes", ("yes", "no")),
    # Under 4.8, whether "a process of a check in a state after" (a report) is among what the state after of a run
    # without a state before shows ("yes": "what its state after ... show is named as for any run") or not ("no").
    "no_before_process": ("yes", ("yes", "no")),
    # Which state of a part is its state before: the state before its command: line ("label", what the script writes),
    # or the first state of the run wherever it stands ("positional": a run whose state before is missing then has its
    # state after read as a state before, which is none, and no state after; what the script of 322bc21 does).
    "states": ("label", ("label", "positional")),
}

#: The readings that the script of 322bc21 was found to take (phase 2), so that only what is not yet explained shows.
SCRIPT_PROFILE: dict[str, str] = {
    "before_control": "drop", "this_run_files": "form", "survived_samples": "this_run", "control_own": "own",
    "control_cleared_commit": "own", "failed_after_cut": "control", "states": "positional",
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

CUT = " <<the line was cut here>>"
MARK = "| "
GIVEN = " (given by docs/design/part_trials.py tempdir)"
NOT_TMP = " (not /tmp)"
NOT_TMP_ALONE = " (not /tmp: this state did not look where the check works)"
UNREAD = "not read: "

STAMP = re.compile(r"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ) (.*)", re.S)
HEADER = re.compile(r"tests/mutation_part\.py, form 4, (a part|a state alone): (.*)", re.S)
OLDER = re.compile(r"tests/mutation_part\.py, (?:a part|a state alone|form (?!4,)\d+, )")
FIRST = re.compile(r"part (\d+)/(\d+): entries (\d+) to (\d+) of the (\d+) selected")
CONTROL_OK = re.compile(r"ok        control \(no change\): (\d+|\?) tests passed")
CONTROL_FAILED = "FAILED    control (no change): the tests do not pass as they are"
ENTRY = (
    ("killed", re.compile(r"killed    (.+): tests failed: (\d+)", re.S)),
    ("SURVIVED", re.compile(r"SURVIVED  (.+): all tests passed", re.S)),
    ("STALE", re.compile(r"STALE     (.+): the text stands (\d+) times in (\S+)", re.S)),
    ("BROKEN", re.compile(r"BROKEN    (.+): pytest ended with exit code (-?\d+) and no test result", re.S)),
)
COUNTS = re.compile(r"(\d+) killed, (\d+) SURVIVED, (\d+) STALE, (\d+) BROKEN")
SAMPLE = re.compile(
    r"sample: load \d+\.\d\d, waited for a processor (?:not known|\d+\.\d s), memory available \d+ MB, "
    r"out-of-memory kills \d+, temporary directory \d+ MB free, configuration files: (none|/.*)"
)
THIS_RUN = re.compile(
    r"this run: \d+ s, \d+ samples at most \d+\.\d s apart, load at most \d+\.\d\d, "
    r"waited for a processor (?:not known|-?\d+\.\d s), memory available at least \d+ MB, out-of-memory kills -?\d+, "
    r"temporary directory at least \d+ MB free, configuration files: (none|/.*?)(?:; DOES NOT COUNT: (.+))?"
)
FILE_REASON = "a file that pytest would read ({})"
REASONS = (
    "less than 500 MB free in the temporary directory",
    "less than 1024 MB of memory available",
    "an out-of-memory kill",
    "a load of 16 or more",
    "two samples more than 60 s apart",
    "its first sample came less than 1 s after the first sample that followed a gap of more than 60 s: the script stood still",
)
REFUSED = "start refused, exit code 2: "
ALTHOUGH = "started with --start-anyway although: "
CUT_OFF = re.compile(r"cut off by signal (\d+)")
EXIT = re.compile(r"exit code: (-?\d+)")
OTHERWISE = re.compile(r"the check ended otherwise, (?:by signal \d+|with exit code -?\d+): tests/mutation_part\.py exits with 4")
FAILED = "tests/mutation_part.py failed: "
LATE = re.compile(r"signal (\d+) came after the end of the check: tests/mutation_part\.py exits with (\d+)")

K_COMMIT = "commit:"
K_STATUS = "git status --porcelain --untracked-files=all:"
K_HIDDEN = (
    "hidden from git status (files marked assume-unchanged or skip-worktree, and untracked files that git ignores, "
    "but those below __pycache__/ and src/pytest_waves.egg-info/):"
)
K_PYTHON = "python:"
K_PIP = "python -m pip list:"
K_TAKEN = "variables taken out of the environment:"
K_SET = "variables of the list that are set in the environment of this command:"
K_NICE = "niceness:"
K_OPTION = "started with --start-anyway:"
K_DIRECTORY = "temporary directory:"
K_FILES = "files that pytest would read as its configuration, there and above:"
K_DF = "df -h "
K_KILLS = "out-of-memory kills (oom_kill in /proc/vmstat):"
K_DIRECTORIES = "directories of a check in the temporary directory:"
K_PROCESSES = "processes of a check, of its runs or of tests/mutation_part.py:"


class Unreadable(Exception):
    """The reader cannot do its work: exit code 2."""


class OutputOfTheScript(Exception):
    """A file that is an output of tests/mutation_records.py: left out, and said so."""


def seconds(stamp: str) -> int:
    try:
        return calendar.timegm(time.strptime(stamp, "%Y-%m-%dT%H:%M:%SZ"))
    except ValueError as error:
        raise Unreadable(f"a time that is none: {stamp}") from error


@dataclass
class State:
    label: str
    time: int
    kind: str  # before, after, alone
    complete: bool = False
    cut: bool = False
    unread: list[str] = field(default_factory=list)
    commit: str = ""
    status: list[str] = field(default_factory=list)  # the lines of git status
    hidden: list[str] = field(default_factory=list)
    python: str = ""
    pip: list[str] = field(default_factory=list)
    anyway: bool | None = None
    directory: str = ""
    note: str = ""  # "", given, not-tmp
    files: list[str] = field(default_factory=list)
    directories: list[str] = field(default_factory=list)
    processes: list[str] = field(default_factory=list)
    missing: str = ""

    @property
    def ok(self) -> bool:
        """Whether it is a state (2.7): every line of its kind, no answer that was not read, not cut."""
        return self.complete and not self.unread and not self.cut

    @property
    def version(self) -> str:
        return self.python.split()[-1] if self.python.split() else ""

    @property
    def clean(self) -> bool:
        return not self.status and not self.hidden

    def hindrances(self, trial: bool) -> list[str]:
        """The reasons of the refusal that it shows."""
        found = []
        if not self.clean:
            found.append("the tree is not clean")
        if self.files:
            found.append("a file of the eight names")
        if self.directories:
            found.append("a directory of a check")
        if self.processes:
            found.append("a process of a check")
        if self.directory != "/tmp" and not (trial and self.note == "given"):
            found.append(f"the temporary directory is {self.directory}")
        if self.unread:
            found.append("a command of the state was not read")
        return found


def parse_state(label: str, moment: int, rest: list[str], kind: str, cut: bool) -> State:
    """The state from the lines that continue the line ``state LABEL`` (their four spaces taken off)."""
    state = State(label, moment, kind, cut=cut)
    lines = list(rest)

    def take(key: str) -> str:
        """The rest of the next line, which has to begin with ``key``: "" or " value"."""
        if not lines or not lines[0].startswith(key):
            raise KeyError(key)
        value = lines.pop(0)[len(key):]
        if value and not value.startswith(" "):
            raise KeyError(key + " (glued)")
        if value.startswith(" " + UNREAD):
            state.unread.append(key)
        return value[1:] if value else ""

    def until(*keys: str) -> list[str]:
        block = []
        while lines and not lines[0].startswith(keys):
            block.append(lines.pop(0))
        return block

    try:
        state.commit = take(K_COMMIT)
        status = take(K_STATUS)
        if status == "empty":
            state.status = []
        elif status == "NOT EMPTY":
            state.status = until(K_HIDDEN)
            if not state.status:
                raise KeyError("git status: NOT EMPTY and no line")
        elif K_STATUS not in state.unread:
            raise KeyError("git status: neither empty nor NOT EMPTY")
        hidden = take(K_HIDDEN)
        if hidden == "":
            state.hidden = until(K_PYTHON)
            if not state.hidden:
                raise KeyError("hidden: no line")
        elif hidden != "none" and K_HIDDEN not in state.unread:
            raise KeyError("hidden: neither none nor a list")
        state.python = take(K_PYTHON)
        if len(state.python.split()) < 2:
            raise KeyError("python: no path and version")
        pip = take(K_PIP)
        if pip == "":
            state.pip = until(K_TAKEN, K_SET)
        elif K_PIP not in state.unread:
            raise KeyError("pip list: a value on its line")
        wording = K_SET if kind == "alone" else K_TAKEN
        take(wording)
        if kind == "before":
            if not re.fullmatch(r"-?\d+; cores: [\d,]+", take(K_NICE)):
                raise KeyError("niceness")
            option = take(K_OPTION)
            if option == "no":
                state.anyway = False
            elif option == "yes: the lines of this part do not count for a full check":
                state.anyway = True
            else:
                raise KeyError("started with --start-anyway: neither yes nor no")
        directory = take(K_DIRECTORY)
        for note, suffix in (("given", GIVEN), ("not-tmp", NOT_TMP_ALONE if kind == "alone" else NOT_TMP)):
            if directory.endswith(suffix):
                state.note, directory = note, directory[: -len(suffix)]
                break
        state.directory = directory
        if not directory.startswith("/"):
            raise KeyError("temporary directory")
        if (directory == "/tmp") != (state.note in ("", "given")) and state.note != "given":
            raise KeyError("temporary directory: the note does not fit")
        files = take(K_FILES)
        state.files = [] if files == "none" else files.split(", ")
        df = take(K_DF + directory + ":")
        if df == "":
            until(K_KILLS)
        elif (K_DF + directory + ":") not in state.unread:
            raise KeyError("df: a value on its line")
        kills = take(K_KILLS)
        if K_KILLS not in state.unread and not kills.isdigit():
            raise KeyError("out-of-memory kills")
        directories = take(K_DIRECTORIES)
        state.directories = [] if directories == "none" else directories.split(", ")
        processes = take(K_PROCESSES)
        if processes == "none":
            if lines:
                raise KeyError("lines after the processes 'none'")
        elif processes == "":
            state.processes = list(lines)
            lines.clear()
            if not state.processes:
                raise KeyError("processes: neither none nor a list")
        else:
            raise KeyError("processes: a value on its line")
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
    sample_from: int = 0
    sample_to: int | None = None
    position: int = 0
    place: int = 0  # its line number in its record (2.3)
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
    form: str  # "a part", "a state alone", or "" for a run whose command line was cut
    command_line: str
    raw: list[bytes] = field(default_factory=list)  # the lines of the run as bytes, for "the same run given twice"
    raw_cut_last: bool = False  # its last line was cut (no end, or the mark of a cut)
    raw_cuts: list[bool] = field(default_factory=list)  # for each line of raw, whether it was cut
    given: int = 0  # the place of its file among what was given
    place: int = 0  # the number of its first line in its record
    key: tuple | None = None  # its command line but for its record (2.4): the Python, the options, the arguments
    failed_where: str = ""  # where the first line of a failure of the script stands: command, control, after-control, after-exit, alone
    failures: list[tuple[str, str]] = field(default_factory=list)  # every such line: (where, text)
    late: int | None = None  # the signal that came after the end of the check
    header_bad: bool = False  # the command line of the first line cannot be split (choice header_unsplittable)
    argv: list[str] = field(default_factory=list)
    helper: str = ""  # the command of docs/design/part_trials.py, or ""
    anyway_option: bool = False
    arguments: list[str] | None = None  # of the check, None for a state alone
    label: str | None = None  # of a state alone
    before: State | None = None
    after: State | None = None
    after_from: str = ""  # "", "own" or "--state"
    states_after: list[State] = field(default_factory=list)
    refused: str | None = None
    although: str | None = None
    command: str | None = None
    command_cut: bool = False
    command_bad: bool = False
    early_cut: int | None = None
    failed: str | None = None
    first: tuple[int, int, int, int, int] | None = None
    first_text: str | None = None
    control: Line | None = None
    lines: list[Line] = field(default_factory=list)
    cut_off: int | None = None
    exit_code: int | None = None
    otherwise: bool = False
    counts_line: str | None = None
    cut_lines: int = 0
    samples: list[tuple[int, list[str]]] = field(default_factory=list)
    anomalies: list[str] = field(default_factory=list)
    gives_state_to: "Run | None" = None
    no_state_ever: bool = False
    blocked_by: "Run | None" = None
    other_split: bool = False  # its first line of the check fits another split than its command
    # filled in by the judgement
    kind: str = ""
    trial: bool = False
    anyway: bool = False
    words: list[str] = field(default_factory=list)
    part: tuple[int, int] | None = None
    part_refused: bool = False
    holds: tuple[int, int] | None = None  # entries, from 1, both included
    versions: str = ""  # check, 3.8.0, other, unknown
    commit: str | None = None
    own: bool = False
    void: list[str] = field(default_factory=list)  # why no line of it counts
    last: int = 0

    @property
    def is_check(self) -> bool:
        """Whether the run started its check: a part whose command line was written whole and can be split."""
        return (
            self.form == "a part" and self.refused is None and self.command is not None and not self.command_bad
            and not self.header_bad
        )

    @property
    def in_rules(self) -> bool:
        return self.is_check and not self.anyway and not self.trial

    def where(self) -> str:
        return f"{Path(self.record).name}#{self.index + 1} ({self.stamp})"


@dataclass
class Item:
    number: int
    stamp: str
    text: str
    continued: list[str] = field(default_factory=list)
    cut: bool = False  # the line was cut
    cut_state: bool = False  # a state whose last line was cut
    raw: list[bytes] = field(default_factory=list)


def _items(path: str, data: bytes) -> list[Item]:
    ends = data.endswith(b"\n")
    pieces = data.split(b"\n")
    if ends:
        pieces = pieces[:-1]
    items: list[Item] = []
    state_open = False  # the last item is a state that may continue
    for number, raw in enumerate(pieces, 1):
        last_piece = number == len(pieces)
        cut = raw.endswith(CUT.encode()) or (last_piece and not ends)
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError as error:
            if not cut:
                raise Unreadable(f"{path}, line {number}: not UTF-8: {error}") from error
            text = raw.decode("utf-8", "replace")
        if cut:
            content = text[: -len(CUT)] if text.endswith(CUT) else text
            if state_open and content.startswith(" "):
                # a line of the state that was cut (also inside its indentation): the state is none
                items[-1].cut_state = True
                items[-1].raw.append(raw)
            else:
                items.append(Item(number, "", content, cut=True, raw=[raw]))
            state_open = False
            continue
        if text.startswith("    ") and state_open:
            items[-1].continued.append(text[4:])
            items[-1].raw.append(raw)
            continue
        found = STAMP.fullmatch(text)
        if found is None:
            raise Unreadable(f"{path}, line {number}: a line in no form of the record: {text[:80]!r}")
        seconds(found[1])
        item = Item(number, found[1], found[2], raw=[raw])
        items.append(item)
        state_open = found[2].startswith("state ")
    return items


def _form_of(item: Item) -> str:
    """The form of a line of the script or of the check, or raise: a line in no form makes the file no record."""
    text = item.text
    if text.startswith(MARK):
        return "check"
    if HEADER.fullmatch(text):
        return "header"
    if text.startswith("state "):
        return "state"
    for form, test in (
        ("refused", lambda t: t.startswith(REFUSED) and len(t) > len(REFUSED)),
        ("although", lambda t: t.startswith(ALTHOUGH) and len(t) > len(ALTHOUGH)),
        ("command", lambda t: t.startswith("command: ")),
        ("sample", lambda t: SAMPLE.fullmatch(t) is not None),
        ("this run", _whole_this_run),
        ("cut off", lambda t: CUT_OFF.fullmatch(t) is not None),
        ("exit", lambda t: EXIT.fullmatch(t) is not None),
        ("otherwise", lambda t: OTHERWISE.fullmatch(t) is not None),
        ("failed", lambda t: t.startswith(FAILED)),
        ("late", lambda t: (found := LATE.fullmatch(t)) is not None and (LATE_ANY[0] or int(found[2]) == 128 + int(found[1]))),
    ):
        if test(text):
            return form
    raise Unreadable(f"line {item.number}: a line in no form that the script writes: {text[:100]!r}")


STRICT_FILES = [True]
LATE_ANY = [False]
DROP_BEFORE_CONTROL = [False]
#: The choices of the judgement in progress, for what the parse of a record needs of them.
CURRENT: dict[str, str] = {}


def _whole_this_run(text: str) -> bool:
    found = THIS_RUN.fullmatch(text)
    if found is None:
        return False
    files = found[1]
    reasons = found[2].split("; ") if found[2] else []
    if not STRICT_FILES[0]:
        reasons = [reason for reason in reasons if not re.fullmatch(r"a file that pytest would read \(.+\)", reason)]
        files = "none"
    expected_first = [FILE_REASON.format(files)] if files != "none" else []
    if reasons[: len(expected_first)] != expected_first:
        return False
    rest = reasons[len(expected_first):]
    positions = [REASONS.index(reason) if reason in REASONS else -1 for reason in rest]
    return -1 not in positions and positions == sorted(set(positions))


def read_record(path: str, choices: dict[str, str], given: int = 0) -> list[Run]:
    try:
        data = Path(path).read_bytes()
    except OSError as error:
        raise Unreadable(f"{path}: {error}") from error
    if not data:
        if choices["empty"] == "none":
            return []
        raise Unreadable(f"{path}: empty, so no record")
    if choices["outputs"] == "first":
        head = data.split(b"\n", 1)[0]
        if re.match(rb"checkout: [0-9a-f]{7,64}, the commit of the check; ", head) or head.startswith(b"cannot read: "):
            raise OutputOfTheScript(path)
    items = _items(path, data)
    first = next((item for item in items if not item.cut), None)
    if first is None:
        return []
    if OLDER.match(first.text) or first.text.startswith("state before") or first.text.startswith("tests/mutation_part.py"):
        if not HEADER.fullmatch(first.text):
            raise Unreadable(f"{path}: a record of an older tests/mutation_part.py")
    runs: list[Run] = []
    bodies: list[list[Item]] = []

    def attach(run: Run, item: Item) -> None:
        """The physical lines of an item, each with whether it was cut, for "the same run given twice"."""
        for index, piece in enumerate(item.raw):
            run.raw.append(piece)
            last = index == len(item.raw) - 1
            run.raw_cuts.append(item.cut or (last and item.cut_state))

    for item in items:
        if item.cut:
            if runs:
                bodies[-1].append(item)
                attach(runs[-1], item)
            continue
        form = _form_of(item)
        if form == "header":
            found = HEADER.fullmatch(item.text)
            assert found is not None
            run = Run(path, len(runs), item.stamp, seconds(item.stamp), found[1], found[2], given=given, place=item.number)
            attach(run, item)
            runs.append(run)
            bodies.append([])
            continue
        if not runs:
            raise Unreadable(f"{path}, line {item.number}: the record does not begin with the command line of the script")
        item.form = form  # type: ignore[attr-defined]
        bodies[-1].append(item)
        attach(runs[-1], item)
    for run in runs:
        run.raw_cut_last = bool(run.raw_cuts) and run.raw_cuts[-1]
    for run, body in zip(runs, bodies):
        _read_header(run, choices)
        _read_run(run, body)
    return runs


def _parse_part_arguments(rest: list[str]) -> tuple[bool, list[str] | None, str | None]:
    """As tests/mutation_part.py reads its arguments after RECORD: (anyway, arguments of the check, label)."""
    if rest[:1] == ["--state"]:
        if len(rest) != 2:
            raise ValueError("--state takes one label")
        return False, None, rest[1]
    if "--" not in rest:
        raise ValueError("no --")
    options, check = rest[: rest.index("--")], rest[rest.index("--") + 1 :]
    anyway = False
    while options:
        option = options.pop(0)
        if option == "--start-anyway":
            anyway = True
            continue
        if option not in ("--nice", "--cores") or not options:
            raise ValueError(f"not understood: {option}")
        options.pop(0)
    return anyway, check, None


#: The commands of docs/design/part_trials.py at e8d91e0 that write a record, with the place of RECORD in their
#: arguments after the command and how the rest is read: "part" as the command of a part reads it after RECORD
#: ([OPTION ...] -- [ARGUMENT ...], or --state LABEL), "check" the arguments of the check directly.
HELPER_COMMANDS = {
    "tempdir": (1, "part"), "conditions": (1, "part"), "part": (0, "part"), "deadlock": (0, "check"),
    "inject": (1, "check"), "blockmark": (0, "check"),
}


def _read_header(run: Run, choices: dict[str, str]) -> None:
    try:
        argv = shlex.split(run.command_line)
    except ValueError as error:
        if choices["header_unsplittable"] == "no-record":
            raise Unreadable(f"{run.where()}: the command line of the script cannot be split: {error}") from error
        run.header_bad = True
        return
    run.argv = argv
    if len(argv) < 3 and choices["header_short"] == "no-record":
        raise Unreadable(f"{run.where()}: the command line of the script has fewer than three words: {run.command_line!r}")
    if len(argv) >= 2 and Path(argv[1]).name == "part_trials.py":
        # A run of the helper: a trial (2.5), whatever its command; what it holds is read as far as it can be.
        run.helper = argv[2] if len(argv) >= 3 else "?"
        anyway, check, label = False, None, None
        found = HELPER_COMMANDS.get(run.helper)
        if found is not None:
            skip, how = found
            rest = argv[4 + skip :]
            try:
                if how == "part":
                    anyway, check, label = _parse_part_arguments(rest)
                else:
                    check = rest
            except ValueError:
                pass
        if run.form == "a state alone" and label is None:
            label = "?"
        if run.form == "a part" and label is not None:
            run.anomalies.append("a state alone through the helper written as a part")
            label = None
        run.anyway_option, run.arguments, run.label = anyway, check, label
        return
    try:
        if len(argv) >= 3 and Path(argv[1]).name == "mutation_part.py":
            if argv[2].startswith("-"):
                raise ValueError("no record")
            anyway, check, label = _parse_part_arguments(argv[3:])
        else:
            raise ValueError("neither the script nor its helper")
    except ValueError as error:
        raise Unreadable(f"{run.where()}: no command line of the script: {error}") from error
    if (label is None) != (run.form == "a part"):
        raise Unreadable(f"{run.where()}: the command line does not fit {run.form!r}")
    run.anyway_option, run.arguments, run.label = anyway, check, label
    if label is None:
        rest = argv[3:]
        run.key = (argv[0], tuple(rest[: rest.index("--")]), tuple(rest[rest.index("--") + 1 :]))


def _check_arguments(arguments: list[str]) -> tuple[tuple[int, int] | None, list[str], bool]:
    """As tests/mutation_check.py reads them: the part, the words, and whether it refuses a --part."""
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


def _read_run(run: Run, body: list[Item]) -> None:
    kind_of_state = "alone" if run.form == "a state alone" else "before"
    last: Line | None = None  # the line of the control or of an entry that the next "this run" line belongs to
    listing = False  # the failing tests of the line "killed" may follow
    for item in body:
        if item.cut:
            run.cut_lines += 1
            if re.match(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ command: ", item.text):
                run.command_cut = True
            continue
        form = item.form  # type: ignore[attr-defined]
        moment = seconds(item.stamp)
        run.last = moment
        if form == "state":
            label = item.text[6:]
            if run.form == "a state alone":
                if run.before is not None:
                    run.anomalies.append("a second state in a state alone")
                run.before = parse_state(label, moment, item.continued, "alone", item.cut_state)
                if run.before.label != run.label:
                    run.anomalies.append(f"the state is labelled {run.before.label!r}, the command says {run.label!r}")
            elif run.before is None and kind_of_state == "before" and (
                CURRENT.get("states", "label") == "positional" or (run.command is None and not run.lines)
            ):
                run.before = parse_state(label, moment, item.continued, "before", item.cut_state)
                if label != "before":
                    run.anomalies.append(f"the first state of a part is labelled {label!r}")
            else:
                state = parse_state(label, moment, item.continued, "after", item.cut_state)
                run.states_after.append(state)
                if run.after is not None:
                    run.anomalies.append("more than one state after")
                else:
                    run.after, run.after_from = state, "own"
            continue
        if item.continued:
            raise Unreadable(f"{run.record}, line {item.number}: lines of a state after a line that begins no state")
        text = item.text
        if form == "refused":
            run.refused = text[len(REFUSED):]
        elif form == "although":
            run.although = text[len(ALTHOUGH):]
        elif form == "command":
            if run.command is not None or run.command_cut:
                run.anomalies.append("more than one command")
                continue
            if run.form != "a part":
                run.anomalies.append("a command in a state alone")
                continue
            run.command = text[9:]
            try:
                given = shlex.split(run.command)
            except ValueError:
                run.command_bad = True
                continue
            if given[2:] != (run.arguments or []) and run.helper != "deadlock":
                run.anomalies.append("the command of the check has other arguments than the script got")
        elif form == "sample":
            shown = SAMPLE.fullmatch(text)[1]  # type: ignore[index]
            files = [] if shown == "none" else shown.split(", ")
            run.samples.append((moment, files))
            if last is not None and last.sample_to is None:
                last.sample_to = len(run.samples) - 1
        elif form == "this run":
            if last is None or last.this_run is not None:
                run.anomalies.append(f"line {item.number}: a 'this run' line that belongs to no line")
            else:
                last.this_run = text[10:]
        elif form == "cut off":
            number = int(CUT_OFF.fullmatch(text)[1])  # type: ignore[index]
            if run.command is None and not run.command_cut:
                run.early_cut = number
            else:
                run.cut_off = number
        elif form == "exit":
            if run.exit_code is not None:
                run.anomalies.append("a second exit code")
            else:
                run.exit_code = int(EXIT.fullmatch(text)[1])  # type: ignore[index]
        elif form == "otherwise":
            run.otherwise = True
        elif form == "failed":
            if run.form == "a state alone":
                where = "alone"  # in the record of the --state form (4.2)
            elif run.command is None or run.command_bad:
                where = "command"  # before the check started: the run did not start its check (4.5)
            elif run.exit_code is not None or run.otherwise or run.late is not None or run.after is not None or (
                run.cut_off is not None and CURRENT.get("failed_after_cut", "end") == "end"
            ):
                where = "after-exit"  # after the check had ended (an exit code, a cut-off, its state after)
            elif run.control is None:
                where = "control"  # before the line of its control, while the check ran
            else:
                where = "after-control"
            run.failures.append((where, text[len(FAILED):]))
            if run.failed is not None:
                run.anomalies.append("a second line of a failure of the script")
                continue
            run.failed = text[len(FAILED):]
            run.failed_where = where
        elif form == "late":
            run.late = int(LATE.fullmatch(text)[1])  # type: ignore[index]
        elif form == "check":
            if run.command is None or run.command_bad:
                run.anomalies.append(f"line {item.number}: a line of the check in a run that did not start its check")
                continue
            check = text[len(MARK):]
            if listing and check.startswith(" " * 12) and last is not None:
                if check == " " * 12 + "...":
                    last.more = True
                else:
                    last.listed.append(check[12:])
                continue
            listing = False
            found = FIRST.fullmatch(check)
            if found is not None:
                if run.first is None and run.control is None:
                    run.first = tuple(int(group) for group in found.groups())  # type: ignore[assignment]
                    run.first_text = check
                continue
            found = CONTROL_OK.fullmatch(check)
            if found is not None or check == CONTROL_FAILED:
                if run.control is not None:
                    run.anomalies.append(f"line {item.number}: a second line of the control")
                    continue
                last = Line(moment, item.stamp, "ok" if found else "FAILED", "", check, found[1] if found else "", run=run, place=item.number)
                last.sample_from = 0  # the sample at the start
                run.control = last
                continue
            for verdict, pattern in ENTRY:
                found = pattern.fullmatch(check)
                if found is not None:
                    break
            if found is not None:
                if run.control is None:
                    run.anomalies.append(f"line {item.number}: a line of an entry before the control")
                    if DROP_BEFORE_CONTROL[0]:
                        continue
                previous_to = last.sample_to if last is not None and last.sample_to is not None else max(0, len(run.samples) - 1)
                last = Line(
                    moment, item.stamp, verdict, found[1], check, found[2] if verdict == "killed" else "",
                    position=len(run.lines), run=run, place=item.number,
                )
                last.sample_from = previous_to
                run.lines.append(last)
                listing = verdict == "killed"
                continue
            if COUNTS.fullmatch(check):
                if run.counts_line is None:
                    run.counts_line = check
                continue
            # all else is output, read as nothing
    for line in ([run.control] if run.control else []) + run.lines:
        to = line.sample_to if line.sample_to is not None else len(run.samples) - 1
        line.samples_files = sorted({file for _moment, files in run.samples[line.sample_from : to + 1] for file in files})


@dataclass
class Result:
    exit_code: int = 2
    error: str = ""
    head: str = ""
    names: list[str] = field(default_factory=list)
    runs: list[Run] = field(default_factory=list)
    measure: Run | None = None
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
    apart_rule: list[Run] = field(default_factory=list)
    empty: list[str] = field(default_factory=list)
    anomalies: list[str] = field(default_factory=list)


#: git as the reader runs it: no lock in .git, no hook of the configuration that could hide a change (1.6).
GIT = ("git", "--no-optional-locks", "-c", "core.fsmonitor=false")
#: Seconds that a command of git may take (the limit of a command of the state, 1.3).
LIMIT = 60
#: How the files hidden from git status are looked for: every ignored file ("files", the rule: no untracked file but
#: below __pycache__/ and src/pytest_waves.egg-info/), or with --directory as the command of a part does ("directory":
#: an ignored directory as a whole is one entry, an empty one among them).
HIDDEN_WAY = ["files"]


def git(repo: Path, *arguments: str, errors_matter: bool = False) -> str:
    environment = {name: value for name, value in os.environ.items() if not name.startswith("GIT_")}
    try:
        done = subprocess.run([*GIT, *arguments], cwd=repo, capture_output=True, text=True, env=environment, timeout=LIMIT)
    except subprocess.TimeoutExpired as error:
        raise Unreadable(f"git {' '.join(arguments)} did not end within {LIMIT} s") from error
    except OSError as error:
        raise Unreadable(f"git cannot be run: {error}") from error
    if done.returncode != 0:
        raise Unreadable(f"git {' '.join(arguments)}: {done.stderr.strip()}")
    if errors_matter and done.stderr.strip():
        raise Unreadable(f"git {' '.join(arguments)} wrote to its error output, so it is not read: {done.stderr.strip()[:200]}")
    return done.stdout


def made_by_python(path: str) -> bool:
    return "__pycache__" in path.split("/")[:-1] or path.startswith("src/pytest_waves.egg-info/")


def load_list(repo: Path) -> tuple[list[str], str]:
    head = git(repo, "rev-parse", "HEAD").strip()
    status = git(repo, "status", "--porcelain", "--untracked-files=all", errors_matter=True)
    if status.strip():
        raise Unreadable(f"the tree of the checkout is not clean: {status.splitlines()[0]}")
    listed = git(repo, "ls-files", "-v", "-z")
    marked = [entry for entry in listed.split("\0") if entry and (entry[:1].islower() or entry[:1] == "S")]
    way = ["--directory"] if HIDDEN_WAY[0] == "directory" else []
    ignored = [
        path for path in git(repo, "ls-files", "-z", "--others", "--ignored", "--exclude-standard", *way).split("\0")
        if path and not made_by_python(path)
    ]
    if marked or ignored:
        raise Unreadable("the tree of the checkout is not clean: a file is hidden from git status: " + ", ".join((marked + ignored)[:3]))
    spec = importlib.util.spec_from_file_location("mutation_check_of_the_checkout", repo / "tests" / "mutation_check.py")
    if spec is None or spec.loader is None:
        raise Unreadable(f"no tests/mutation_check.py in {repo}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    dont_write = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        spec.loader.exec_module(module)
    except Exception as error:  # noqa: BLE001
        raise Unreadable(f"the list cannot be read: {error}") from error
    finally:
        sys.dont_write_bytecode = dont_write
    names = [mutation.name for mutation in module.MUTATIONS]
    if not names:
        raise Unreadable("its list MUTATIONS holds no entry (4.3)")
    return names, head


def pip_rows(pip: list[str]) -> list[tuple[str, ...]]:
    return [tuple(line.split()) for line in pip]


def versions_of(state: State | None, measure: State | None) -> str:
    """check, 3.8.0 or other: the version of Python and the pip list of a state before against the measure's."""
    if state is None or measure is None or not state.ok or not measure.ok:
        return "unknown"
    if state.version != measure.version:
        return "other"
    if state.pip == measure.pip:
        return "check"
    mine, theirs = pip_rows(state.pip), pip_rows(measure.pip)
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
        HIDDEN_WAY[0] = choices["hidden_way"]
        result.names, result.head = load_list(repo)
        runs: list[Run] = []
        STRICT_FILES[0] = choices["this_run_files"] == "strict"
        LATE_ANY[0] = choices["late_number"] == "any"
        DROP_BEFORE_CONTROL[0] = choices["before_control"] == "drop"
        CURRENT.clear()
        CURRENT.update(choices)
        for given, record in enumerate(records):
            try:
                found = read_record(record, choices, given)
            except OutputOfTheScript:
                result.anomalies.append(f"{record}: an output of the script, left out")
                continue
            if not found:
                result.empty.append(record)
            runs += found
        _judge(result, runs, tests, choices)
    except Unreadable as error:
        result.exit_code, result.error = 2, str(error)
    return result


CUT_BYTES = CUT.encode()


def _prefix(short: Run, long: Run) -> bool:
    """The lines of ``short`` are those of ``long`` or their beginning, its last line perhaps cut (2.2): a beginning
    of the other's line with the mark of a cut taken off, compared as bytes (a line cut inside a character)."""
    n = len(short.raw)
    if n == 0 or n > len(long.raw) or short.raw[: n - 1] != long.raw[: n - 1]:
        return False
    last, other = short.raw[n - 1], long.raw[n - 1]
    if last == other:
        return True
    if not short.raw_cuts[n - 1]:
        return False
    piece = last[: -len(CUT_BYTES)] if last.endswith(CUT_BYTES) else last
    other = other[: -len(CUT_BYTES)] if other.endswith(CUT_BYTES) else other
    return other.startswith(piece)


def _same(one: Run, other: Run) -> bool:
    return _prefix(one, other) or _prefix(other, one)


def control_state(run: Run, tests: int) -> str:
    """ok, short (ok without the number of tests), failed, ended (missing: the check ended with an exit code before
    it), script (missing: the script failed before it) or cut (missing: the part was cut off before it)."""
    if run.control is not None:
        if run.control.verdict == "FAILED":
            return "failed"
        if run.control.number != str(tests) and run.own:
            return "short"
        return "ok"
    if run.failed is not None and run.failed_where in ("command", "control"):
        return "script"  # the line of a failure takes precedence (2.1)
    if run.exit_code is not None or run.otherwise:
        return "ended"  # [C14]
    return "cut"  # a signal, a kill of the group, a restart, or a record that filled (4.1); a failure after a cut-off


def _judge(result: Result, runs: list[Run], tests: int, choices: dict[str, str]) -> None:
    names = result.names
    count = len(names)
    number_of = {name: index + 1 for index, name in enumerate(names)}
    # The same run given twice (2.2): the same start and command line, the lines of one those of the other or their
    # beginning; at two places of one record only when both started their check.
    groups: dict[tuple[str, str], list[Run]] = {}
    for run in runs:
        groups.setdefault((run.stamp, run.command_line), []).append(run)
    for group in groups.values():
        for index, one in enumerate(group):
            for other in group[index + 1 :]:
                started = (one.is_check, other.is_check)
                if one.given == other.given and not all(started):
                    continue
                if one.given != other.given and not any(started) and choices["twice_unstarted"] == "no":
                    continue
                if _same(one, other):
                    raise Unreadable(f"the same run is given twice: {one.where()} and {other.where()}")
    # Trials and runs with the option, told by the command line as well (2.5).
    for run in runs:
        states = [run.before, *run.states_after]
        by_line = (
            choices["trial_by_line"] == "any" and bool(run.helper)
            or choices["trial_by_line"] == "tempdir" and run.helper == "tempdir"
        )
        run.trial = by_line or any(state is not None and state.note == "given" for state in states)
        run.anyway = run.form == "a part" and (run.anyway_option or bool(run.before is not None and run.before.ok and run.before.anyway))
    # The state after: the first state alone after the run, in its record, that is a state.
    by_record: dict[tuple[int, str], list[Run]] = {}
    for run in runs:
        by_record.setdefault((run.given, run.record), []).append(run)
    for group in by_record.values():
        for index, run in enumerate(group):
            if not run.is_check or (run.after is not None and run.after.ok):
                continue
            for later in group[index + 1 :]:
                if later.is_check:
                    run.no_state_ever = True
                    run.blocked_by = later
                    break
                if later.form != "a state alone" or later.before is None or not later.before.ok or later.gives_state_to is not None:
                    continue
                if later.trial and not run.trial:
                    if choices["helper_state"] == "skip":
                        continue
                    run.no_state_ever = True
                    break
                run.after, run.after_from, later.gives_state_to = later.before, "--state", run
                break
    # The order of the runs (2.3): by what the records hold, never by the paths ("tie": "path" is the reading of
    # ea6c291), and in the end by their bytes, so that the order in which they are given decides nothing.
    if choices["tie"] == "path":
        runs = sorted(runs, key=lambda run: (run.start, str(Path(run.record).resolve()), run.index))
    elif choices["tie"] == "content-path":
        runs = sorted(runs, key=lambda run: (run.start, run.place, run.command_line, str(Path(run.record).resolve()), run.given, run.index))
    else:
        runs = sorted(runs, key=lambda run: (run.start, run.place, run.command_line, run.raw))
    result.runs = runs
    sequence = {id(run): index for index, run in enumerate(runs)}
    # What each run is.
    for run in runs:
        result.anomalies += [f"{run.where()}: {text}" for text in run.anomalies]
        state = run.before
        if state is not None and (state.ok or choices["none_state_commit"] == "read"):
            run.commit = state.commit
        run.own = run.commit == result.head
        if run.form == "a state alone":
            run.kind = "a state alone" + (" (through the helper)" if run.trial else "")
            continue
        if run.header_bad:
            run.kind = "a run whose first line cannot be split"
            continue
        if run.arguments is not None:
            run.part, run.words, run.part_refused = _check_arguments(run.arguments)
        else:
            run.part, run.words, run.part_refused = None, ["?"], False  # a run of the helper not read further
        what = (
            "a run by name" if run.words
            else f"a part {run.part[0]}/{run.part[1]} of the whole list" if run.part
            else "a run of the whole list"
        )
        if run.refused is not None:
            run.kind = f"a start that was refused ({what})"
        elif not run.is_check:
            run.kind = f"a run that did not start its check ({what})"
        elif run.trial:
            run.kind = f"a trial ({what})"
        elif run.anyway:
            run.kind = f"a start with --start-anyway ({what})"
        else:
            run.kind = what
    checks = [run for run in runs if run.is_check]
    # The measure of the versions: the run without words that started first, of the commit of the check, neither with
    # the option nor a trial; where there is none, the run that started its check first, of those with a state
    # before, neither with the option nor a trial.
    candidates = [
        run for run in checks
        if run.in_rules and not run.words and not run.part_refused and run.own and run.before is not None and run.before.ok
    ]
    if not candidates:
        candidates = [
            run for run in checks
            if run.before is not None and run.before.ok and (run.in_rules or choices["measure_fallback"] == "any")
        ]
    result.measure = candidates[0] if candidates else None
    for run in checks:
        run.versions = versions_of(run.before, result.measure.before if result.measure else None)
    # What each run holds, and why no line of it counts.
    for run in checks:
        if not run.words and not run.part_refused:
            if run.part is None:
                run.holds = (1, count)
            else:
                k, n = run.part
                low, high = (k - 1) * count // n + 1, k * count // n
                run.holds = (low, high) if low <= high else None
            if run.first is not None and run.part is not None and run.holds is not None:
                k, n, first, last, selected = run.first
                if (k, n) != run.part or selected != count or (first, last) != run.holds:
                    run.other_split = True
        if not run.in_rules:
            run.void.append("used in no rule (" + ("a trial" if run.trial else "started with --start-anyway") + ")")
            continue
        before, after = run.before, run.after
        if before is None or not before.ok:
            run.void.append("no state before" if before is None else f"a state before that is none ({before.missing or 'not read' if not before.cut else 'cut'})")
        else:
            hindrances = before.hindrances(run.trial)
            if hindrances:
                run.void.append("the state before shows a reason of the refusal: " + ", ".join(hindrances))
                result.with_report.append(f"{run.where()}: the state before shows a reason of the refusal and it was not started with the option")
        if run.versions == "3.8.0":
            run.void.append("a run with pytest-xdist 3.8.0: listed apart")
        elif run.versions == "other":
            run.void.append("neither the versions of the measure nor pytest-xdist 3.8.0 alone")
        elif run.versions == "unknown":
            run.void.append("its versions cannot be read")
        if not run.own:
            run.void.append("a run of another commit than the checkout's: listed apart")
        situation = control_state(run, tests)
        if situation == "failed":
            run.void.append("the control failed")
        elif situation == "short":
            run.void.append(f"the control gives {run.control.number} tests, not {tests}")  # type: ignore[union-attr]
        elif situation == "ended":
            run.void.append("no control: the check ended with an exit code before it")
        elif situation == "script":
            run.void.append("no control: the script failed before it")
        elif situation == "cut":
            run.void.append("no control: the part was cut off before it")
        if run.no_state_ever:
            run.void.append("no state after can be written for it any more")
        elif after is None or not after.ok:
            run.void.append("no state after (the --state form writes it)" if after is None else "a state after that is none")
        elif before is not None and before.ok:
            differences = [
                text for text, holds in (
                    ("another commit", after.commit != before.commit),
                    ("a tree that is not clean", not after.clean),
                    (
                        "another Python",
                        after.python != before.python if choices["python_after"] == "line" else after.version != before.version,
                    ),
                    ("another pip list", after.pip != before.pip),
                ) if holds
            ]
            if differences:
                run.void.append("the state after differs from the state before: " + ", ".join(differences))
    result.apart_commit = [run for run in checks if run.in_rules and not run.own]
    result.apart_380 = [run for run in checks if run.in_rules and run.versions == "3.8.0"]
    result.apart_rule = [run for run in checks if not run.in_rules]

    def order(line: Line) -> tuple:
        assert line.run is not None
        if choices["tie"] == "path":
            return (line.time, str(Path(line.run.record).resolve()), line.run.index, line.position)
        return (line.time, line.run.start, line.place, line.run.command_line, sequence[id(line.run)], line.position)

    def is_mine(run: Run) -> bool:
        return run.in_rules and run.own and run.versions == "check"

    every: dict[str, list[Line]] = {}
    for run in checks:
        for line in run.lines:
            every.setdefault(line.name, []).append(line)
            if line.name not in number_of and not run.anyway and not run.trial:
                if run.own or (run.commit is None and choices["unknown_no_state"] == "flag"):
                    result.unknown.append(f"{run.where()}: {line.text}")
            if run.holds is not None and line.name in number_of and not run.holds[0] <= number_of[line.name] <= run.holds[1]:
                result.anomalies.append(f"{run.where()}: a line of entry {number_of[line.name]}, which the run does not hold")
        if len({line.name for line in run.lines}) != len(run.lines):
            result.anomalies.append(f"{run.where()}: an entry has two lines in one run")

    def stale_runs(run: Run) -> bool:
        if not run.in_rules:
            return False
        if run.own:
            return True
        if run.commit is None:
            return choices["stale_unknown_commit"] == "reports"
        return choices["stale_other_commit"] == "reports"

    for name in [*names, *(name for name in every if name not in number_of)]:
        lines = sorted(every.get(name, []), key=order)
        for line in lines:
            assert line.run is not None
            line.meets = (
                line.verdict == "killed" and line.number.isdigit() and int(line.number) <= 5
                and bool(line.listed) and all(test in FIVE for test in line.listed)
            )
            line.reasons = list(line.run.void)
            if line.verdict == "STALE":
                pass  # neither a mark nor a missing "this run" line keeps it from counting
            elif line.verdict == "SURVIVED":
                shown = line.samples_files if (line.this_run is None or choices["survived_samples"] == "union") else []
                if line.marked_for_file or shown:
                    line.reasons.append("a sample of its run shows a file of the eight names")
            else:
                if line.this_run is None:
                    line.reasons.append("no 'this run' line")
                elif line.marked:
                    line.reasons.append("its run is marked: " + line.this_run.split("; DOES NOT COUNT: ", 1)[1])
                if line.verdict == "killed" and not line.listed:
                    line.reasons.append("a line killed that lists no failing test")
        mine = [line for line in lines if line.run is not None and is_mine(line.run)]
        pool = mine if choices["pool"] == "own" else [line for line in mine if not line.reasons]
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
        stale = [line for line in lines if line.verdict == "STALE" and line.run is not None and stale_runs(line.run)]
        verdicts = sorted({line.verdict for line in counting})
        if len(meeting) > 1:
            result.verdicts[name] = None
            result.reported[name] = "a second line meets the rule of the five tests"
        elif stale and not (verdicts == ["STALE"] and all(line in counting for line in stale) and choices["stale_alone"] == "verdict"):
            result.verdicts[name] = None
            result.reported[name] = "a line STALE" + (": its lines that count differ" if len(verdicts) > 1 else "")
        elif not counting:
            result.verdicts[name] = None
        elif len(verdicts) == 1:
            result.verdicts[name] = verdicts[0]
        else:
            result.verdicts[name] = None
            result.reported[name] = "its lines that count differ: " + ", ".join(f"{line.verdict} at {line.stamp}" for line in counting)
        if len(meeting) > 1 or stale:
            continue  # no entry with a line STALE, and none reported for a second line that meets the rule, is named
        # To run again by name.
        again: list[str] = []

        def later_counting(moment: tuple) -> bool:
            return any(order(line) > moment for line in counting)

        counted_ab = [line for line in counting if line.verdict in ("SURVIVED", "BROKEN")]
        for line in mine:
            if line.verdict in ("SURVIVED", "BROKEN") and not later_counting(order(line)):
                if line in counting and any(order(other) < order(line) for other in counted_ab):
                    pass  # the run again of plan line 199: it names the entry no more
                else:
                    again.append(f"a line {line.verdict} ({line.run.where()})")  # type: ignore[union-attr]
            own_reasons = [
                reason for reason in line.reasons
                if reason.startswith(("no 'this run'", "its run is marked", "a sample of its run", "a line killed that lists"))
            ]
            if own_reasons and not later_counting(order(line)):
                again.append(f"its line does not count: {own_reasons[0]} ({line.run.where()})")  # type: ignore[union-attr]
        if meeting:
            first = meeting[0]
            pool_again = mine if choices["ran_again"] == "own" else lines
            if not any(order(line) > order(first) for line in pool_again):
                again.append(f"the rule of the five tests sends its line back ({first.run.where()})")  # type: ignore[union-attr]
        for run in checks:
            if not is_mine(run):
                continue
            if run.no_state_ever:
                held = (run.holds is not None and run.holds[0] <= number_of[name] <= run.holds[1]) or any(line.name == name for line in run.lines)
                if held and not any(line.time > run.start or (line.time == run.start and line.run is not run) for line in counting):
                    again.append(f"its run can get no state after any more ({run.where()})")
                continue
            if run.words:
                continue
            situation = control_state(run, tests)
            if situation not in ("ok", "short", "cut"):
                continue  # the part runs again (to be dealt with): its entries are not named one by one
            if situation == "short" and choices["noline_control"] == "full":
                continue
            held = run.holds is not None and run.holds[0] <= number_of[name] <= run.holds[1]
            if held and all(line.name != name for line in run.lines):
                cleared = (
                    any(line.time > run.start or (line.time == run.start and line.run is not run) for line in counting)
                    if choices["noline"] == "later" else bool(counting)
                )
                if not cleared:
                    again.append(f"no line in {run.kind} ({run.where()})" + (" (cut off before its control)" if situation == "cut" else ""))
        if again:
            result.again[name] = again
    # Over all records: what the runs without words hold.
    holders: dict[int, list[Run]] = {}
    for run in checks:
        if run.holds is None or not is_mine(run):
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
    _dealt_with(result, runs, checks, tests, choices, sequence)
    # The exit code.
    complete = not result.missing
    killed = all(result.verdicts.get(name) == "killed" for name in names)
    result.exit_code = 0 if complete and killed and not result.again and not result.unknown else 1


def selects_nothing(run: Run, names: list[str]) -> bool:
    """Whether the check selects no entry for the run (4.7): a --part that it refuses, an empty part, or words that
    select nothing; such a run ends with exit code 1 before its control."""
    if run.part_refused:
        return True
    if run.arguments is None:
        return False  # a run of the helper whose arguments are not read
    selected = sum(1 for name in names if not run.words or any(word in name for word in run.words))
    if selected == 0:
        return True
    if run.part is not None:
        k, n = run.part
        return (k - 1) * selected // n == k * selected // n
    return False


def _dealt_with(result: Result, runs: list[Run], checks: list[Run], tests: int, choices: dict[str, str],
                sequence: dict[int, int]) -> None:
    """What is to be dealt with before the next part starts (plan line 225 at 322bc21)."""
    later = lambda one, other: sequence[id(other)] > sequence[id(one)]  # noqa: E731
    places = {"command": "before the command: line", "control": "before the line of the control",
              "after-control": "after the line of the control", "after-exit": "after the check ended",
              "alone": "in the record of the --state form"}
    # 4.2: every line "tests/mutation_part.py failed" of a run neither started with the option nor a trial, wherever
    # it stands; before the control the run is besides a control that failed, before the command: line a run that did
    # not start its check (below).
    for run in runs:
        if run.trial or run.anyway or run.anyway_option:
            continue
        for where, text in run.failures:
            result.with_report.append(f"{run.where()}: tests/mutation_part.py failed {places[where]}: {text}")
    for run in checks:
        where = run.where()
        stale_reported = run.in_rules and (run.own or (run.commit is None and choices["stale_unknown_commit"] == "reports"))
        if stale_reported and any(line.verdict == "STALE" for line in run.lines):
            result.with_report.append(f"{where}: a line STALE")
        if not run.in_rules:
            continue
        if run.before is None or not run.before.ok:
            result.with_report.append(f"{where}: a run without a state before")
            if choices["no_before_stop"] == "yes":
                # 4.8: nothing more but its failure lines and its lines STALE (above), and what its state after and its
                # samples show (below, and the process of a check in its state after)
                if choices["no_before_process"] == "yes" and run.after is not None and run.after.ok and run.after.processes:
                    result.with_report.append(f"{where}: a process of a check in the state after")
                continue
        if run.other_split:
            result.with_report.append(f"{where}: its first line, {run.first_text!r}, fits another split than its command")
        differs = next((r for r in run.void if r.startswith("the state after differs")), None)
        if differs is not None:
            result.with_report.append(f"{where}: {differs}")
        if run.after is not None and run.after.ok and run.after.processes:
            result.with_report.append(f"{where}: a process of a check in the state after")
        if run.versions == "other":
            result.with_report.append(f"{where}: neither the versions of the measure nor pytest-xdist 3.8.0 alone")
        situation = control_state(run, tests)
        skip_control = (
            choices["control_noentry"] == "skip" and selects_nothing(run, result.names)
            or choices["control_own"] == "own" and not run.own
        )
        if situation in ("failed", "short", "ended", "script") and not skip_control:
            def cleared_by(other: Run) -> bool:
                if other is run or not later(run, other) or not other.in_rules or other.versions != run.versions:
                    return False
                if (other.part, other.words) != (run.part, run.words):
                    return False
                if choices["control_cleared_commit"] == "own" and not other.own:
                    return False
                return choices["control_cleared"] == "ran" or control_state(other, tests) == "ok"
            if not any(cleared_by(other) for other in checks):
                result.without_report.append(f"{where}: the control ({situation}): find the cause and run the part again")
        # A run by name with pytest-xdist 3.8.0 that was cut off, before or after its control (2.1).
        cut = run.exit_code is None and not run.otherwise and (run.failed is None or choices["x380_failed"] == "yes")
        if run.words and run.versions == "3.8.0" and cut:
            def ended(other: Run) -> bool:
                return (
                    other is not run and other.in_rules and other.own and other.versions == "3.8.0"
                    and other.arguments == run.arguments and (other.exit_code is not None or other.otherwise)
                    and (later(run, other) or choices["x380_later"] == "any")
                )
            if not any(ended(other) for other in checks):
                result.without_report.append(f"{where}: a run by name with pytest-xdist 3.8.0 that was cut off: run it again with 3.8.0")
        if run.no_state_ever:
            result.without_report.append(f"{where}: no state after can be written for it any more")
        elif run.after is None or not run.after.ok:
            result.without_report.append(f"{where}: no state after: run the --state form")
    for run in runs:
        if run.form == "a state alone" and run.before is not None and run.before.ok and run.before.note == "not-tmp" and not run.trial:
            result.with_report.append(f"{run.where()}: a state alone whose temporary directory is not /tmp")
        if run.form != "a part" or run.is_check or run.header_bad:
            continue
        if run.refused is not None and not (choices["refused_failed"] == "not-started" and run.failures):
            continue
        # A run that did not start its check (2.4): named until a run of the same command line but for its record,
        # neither with the option nor a trial, has started its check; a run with the option or a trial is not named.
        if run.trial or run.anyway_option or run.anyway:
            continue
        if choices["no_before_report"] == "any" and (run.before is None or not run.before.ok):
            result.with_report.append(f"{run.where()}: a run without a state before")

        def same(other: Run) -> bool:
            if choices["same_command"] == "arguments":
                return other.arguments == run.arguments
            if choices["same_command"] == "line":
                return other.command_line == run.command_line
            return other.key is not None and other.key == run.key

        if not any(other.in_rules and later(run, other) and same(other) for other in checks):
            result.without_report.append(f"{run.where()}: a run that did not start its check")
    # A run that started its check after the last line of a run and before the --state form wrote its state after.
    for run in checks:
        if run.after_from != "--state" or run.after is None:
            continue
        if choices["no_before_stop"] == "yes" and run.in_rules and (run.before is None or not run.before.ok):
            continue
        between = [other for other in checks if other is not run and run.last < other.start < run.after.time]
        if between:
            result.with_report.append(f"{run.where()}: {between[0].where()} started its check before the --state form wrote the state after")
    # What the states and samples show of the machine.
    states = []
    for run in runs:
        if run.before is not None and run.before.ok and run.gives_state_to is None:
            states.append((run, run.before, "before" if run.form == "a part" else "alone"))
        for state in run.states_after:
            if state.ok:
                states.append((run, state, "after"))
        if run.gives_state_to is not None and run.before is not None:
            states.append((run.gives_state_to, run.before, "after"))
    later_before = lambda moment: [other.before for other in runs if other.form == "a part" and other.before is not None and other.before.ok and other.before.time > moment]  # noqa: E731
    for run, state, which in states:
        for kind, things, attribute in (("a file of the eight names", state.files, "files"), ("a directory of a check", state.directories, "directories")):
            for thing in things:
                if any(thing not in getattr(other, attribute) for other in later_before(state.time)):
                    continue
                result.without_report.append(f"{run.where()}: the state {which} shows {kind}: {thing}")
        if state.processes and (which in ("before", "alone") or not run.in_rules):
            if not any(not other.processes for other in later_before(state.time)):
                result.without_report.append(f"{run.where()}: the state {which} shows a process of a check")
        if not state.clean and (which == "before" or not run.in_rules):
            if not any(other.clean for other in later_before(state.time)):
                result.without_report.append(f"{run.where()}: the state {which} shows a tree that is not clean")
    for run in checks:
        shown = sorted({file for moment, files in run.samples for file in files})
        for file in shown:
            moments = [moment for moment, files in run.samples if file in files]
            if not any(file not in other.files for other in later_before(max(moments))):
                result.without_report.append(f"{run.where()}: a sample shows a file of the eight names: {file}")


def show(result: Result, tests: int) -> str:
    out: list[str] = []
    say = out.append
    if result.error:
        return f"cannot read: {result.error}\nexit code 2"
    names = result.names
    number_of = {name: index + 1 for index, name in enumerate(names)}
    say(f"the checkout: {result.head[:12]}, {len(names)} entries, {tests} tests")
    for record in result.empty:
        say(f"an empty file, which holds no run: {record}")
    say("the measure of the versions: " + (result.measure.where() if result.measure else "none"))
    for run in result.runs:
        say(f"== {run.where()}: {run.kind}")
        for where, text in run.failures:
            say(f"   the script failed ({where}): {text}")
        if run.form == "a state alone":
            if run.gives_state_to is not None:
                say(f"   gives its state to {run.gives_state_to.where()}")
            if run.before is not None:
                say(f"   commit {run.before.commit[:12]}, {run.before.python}, a state: {run.before.ok}" + (f" ({run.before.missing})" if run.before.missing else ""))
            continue
        before, after = run.before, run.after
        if before is not None:
            say(f"   commit {before.commit[:12]} ({'the checkout' if run.own else 'ANOTHER'}), {before.python}, versions: {run.versions or '-'}, a state: {before.ok}")
        if run.refused is not None:
            say(f"   refused: {run.refused}")
            continue
        if not run.is_check:
            continue
        say(f"   first line: {run.first_text}; holds: {run.holds}")
        say(f"   control: {run.control.text if run.control else None}" + (f"; this run: {run.control.this_run}" if run.control and run.control.this_run else ""))
        end = [f"exit code {run.exit_code}" if run.exit_code is not None else "no exit code"]
        if run.cut_off is not None:
            end.append(f"cut off by signal {run.cut_off}")
        if run.late is not None:
            end.append(f"signal {run.late} came after the end of the check")
        end.append(f"control: {control_state(run, tests)}")
        end.append("no state after" if after is None else f"state after from {run.after_from}" + ("" if after.ok else " (none)"))
        say("   ended: " + ", ".join(end))
        if run.void:
            say("   NO LINE COUNTS: " + "; ".join(run.void))
        for line in run.lines:
            number = number_of.get(line.name, "?")
            own = [r for r in line.reasons if r not in run.void]
            say(f"   {line.stamp} {line.verdict:9} {number:>3} {line.name[:60]}: " + ("counts" if not line.reasons else "does not count: " + "; ".join(own) if own else "does not count (the run)"))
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
        key = str(result.verdicts.get(name)) if name not in result.reported else "reported"
        tally[key] = tally.get(key, 0) + 1
    say("   verdicts: " + ", ".join(f"{count} {verdict}" for verdict, count in sorted(tally.items())))
    for name in names:
        verdict = result.verdicts.get(name)
        if verdict != "killed" and (result.lines.get(name) or name in result.reported):
            say(f"   {number_of[name]:>3} {name}: {verdict or 'no verdict'}" + (f" (REPORTED: {result.reported[name]})" if name in result.reported else ""))
    for label, group in (("of another commit", result.apart_commit), ("with pytest-xdist 3.8.0", result.apart_380), ("used in no rule", result.apart_rule)):
        if group:
            say(f"== runs {label}, listed apart: " + ", ".join(run.where() for run in group))
    if result.anomalies:
        say("== anomalies")
        out.extend(f"   {text}" for text in result.anomalies)
    say(f"exit code {result.exit_code}")
    return "\n".join(out)


def _ranges(numbers: list[int]) -> str:
    pieces: list[list[int]] = []
    for number in numbers:
        if pieces and pieces[-1][1] == number - 1:
            pieces[-1][1] = number
        else:
            pieces.append([number, number])
    return ", ".join(str(a) if a == b else f"{a} to {b}" for a, b in pieces)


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
