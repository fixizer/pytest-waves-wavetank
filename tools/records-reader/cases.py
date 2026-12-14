#!/usr/bin/env python3
"""The cases of the differential test: ``python -B cases.py`` writes them below cases/ (see gen.py and diff.py).

Each case has the exit code that the rules give by the reviewer's reading (``expect``), or None where the rules
leave it open, and the rule in a sentence.  X is entry 265, whose name has ``: ``, ``"`` and ``'``.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gen import *  # noqa: F401,F403,E402
from gen import (  # noqa: E402
    CASES, COUNT, END, ENV, ENV_380, FIVE, HEAD, NAMES, OTHER_COMMIT, OTHERS, PARTS, PIP, PIP_380, PIP_MORE, START,
    Cases, Run, bounds, by_name, holder, part, part_name, record_path, started, state_alone, utc, whole,
)

c = Cases()
R = record_path
X = 265
KX = holder(X)  # part 24: entries 259 to 269
K7 = 7  # part 7: entries 68 to 78
LOW7, HIGH7 = bounds(7, PARTS)
ENV380 = {"python": ENV_380, "pip": PIP_380}
LATER = END + 600


def P(k: int, record: str | None = None, start: int | None = None, **kw: object) -> str:
    return part(R(record or part_name(k)), k, PARTS, START[k] if start is None else start, **kw).text()


def BN(numbers: list[int], record: str = "by-name-1.txt", start: int = LATER, **kw: object) -> str:
    return by_name(R(record), numbers, start, **kw).text()


def PX(**entry: object) -> dict[int, str]:
    """Part 24 with entry X as given."""
    return {KX: P(KX, special={X: entry})}


# ---------------------------------------------------------------- A. the base and the order of the records
c.case("A01-base", expect=0, rule="29 parts, every entry killed, every line counts")
c.case("A02-base-reversed", order="reversed", expect=0, rule="the order of the records given does not matter")
c.case("A03-one-record-holds-all-parts", {"all.txt": "".join(c.base[k] for k in range(1, PARTS + 1))}, base=False,
       expect=0, rule="a record can hold several runs of the script")
c.case("A04-same-record-twice", records=[c.base_path(k) for k in range(1, PARTS + 1)] + [c.base_path(3)],
       expect=None, rule="not in the rules; the implementer: the same run given twice is exit code 2")
c.case("A05-copy-of-a-record-beside-it", {"copy-of-part-03.txt": c.base[3]},
       expect=None, rule="not in the rules; the same run in two files")
c.case("A06-two-parts-start-in-the-same-second", replace={2: P(2, start=START[1])},
       expect=0, rule="the part that started first is one of two with the same time; both have the same versions")
c.case("A07-part-state-alone-and-run-again-in-one-record",
       replace={KX: P(KX, special={X: {"marks": ["load"]}})
                + state_alone(R(part_name(KX)), LATER - 60, "between two parts")
                + by_name(R(part_name(KX)), [X], LATER).text()},
       expect=0, rule="a record holds a part, a state alone and a run again; the later line counts")
c.case("A08-run-with-3.8.0-starts-before-the-first-part",
       {"xdist-3.8.0-1.txt": BN([117, 119], "xdist-3.8.0-1.txt", start=START[1] - 3600, **ENV380)}, order="files-first",
       expect=0, rule="the versions are those of the PART that started first, not of the run that started first")

# ---------------------------------------------------------------- B. what the runs without words hold
c.case("B01-part-missing", drop=[K7], expect=1, rule="the runs without words do not hold entries 68 to 78")
c.case("B02-part-missing-entries-all-by-name", {"by-name-1.txt": BN(list(range(LOW7, HIGH7 + 1)))}, drop=[K7],
       expect=1, rule="exit 0 only when the runs WITHOUT WORDS hold entries 1 to n; every entry is killed by name")
c.case("B03-part-of-another-split-beside", {"part-03-of-28.txt": part(R("part-03-of-28.txt"), 3, 28, LATER).text()},
       expect=0, rule="a part of another split: the entries held twice are named, exit code 0")
c.case("B04-parts-of-another-split-instead",
       {"part-02-of-28.txt": part(R("part-02-of-28.txt"), 2, 28, LATER).text(),
        "part-03-of-28.txt": part(R("part-03-of-28.txt"), 3, 28, LATER + 6000).text()}, drop=[3],
       expect=0, rule="parts 2/28 and 3/28 hold entries 12 to 35, so 23 to 33 of the missing part 3/29")
c.case("B05-part-ran-twice-both-good", {"part-07-of-29-again.txt": P(7, "part-07-of-29-again.txt", LATER)},
       expect=0, rule="a part that ran twice is named; both lines of each entry are killed")
c.case("B06-run-of-the-whole-list-alone", {"whole.txt": whole(R("whole.txt"), START[1]).text()}, base=False,
       expect=0, rule="a run of the whole list holds entries 1 to n")
c.case("B07-run-with-words-and-part-1-of-2", {"by-name-1.txt": BN([114], arguments=["--part", "1/2", NAMES[113]], first="part 1/2: entries 1 to 1 of the 2 selected")},
       expect=0, rule="a run with words is a run by name, whatever --part it has")
c.case("B07b-run-with-words-and-part-instead-of-a-part",
       {"by-name-1.txt": BN(list(range(113, 124)), arguments=["--part", "1/1", *NAMES[112:123]], first="part 1/1: entries 1 to 11 of the 11 selected")},
       drop=[11], expect=1, rule="a run with words holds no entries for the check of the end, whatever its first line says")
c.case("B08-first-line-of-another-split-than-the-command",
       replace={3: P(3, first="part 3/28: entries 24 to 35 of the 326 selected")},
       expect=None, rule="impossible record: the command says --part 3/29, the first line part 3/28")
c.case("B09-part-refused-by-the-check-instead",
       {"part-29-of-28.txt": by_name(R("part-29-of-28.txt"), [], LATER, arguments=["--part", "29/28"], control=False,
                                     first="--part takes K/N with 1 <= K <= N, not '29/28'", finish={"exit_code": 1, "counts": False}).text()},
       drop=[29], expect=1, rule="a --part that the check refuses holds no entries")
c.case("B10-empty-part-beside",
       {"part-1-of-400.txt": by_name(R("part-1-of-400.txt"), [], LATER, arguments=["--part", "1/400"], control=False,
                                     first="part 1/400 of the 326 selected entries is empty: choose fewer parts", finish={"exit_code": 1, "counts": False}).text()},
       expect=0, rule="an empty part holds no entries and has no control; nothing changes")
c.case("B11-first-line-of-a-list-of-325", replace={7: P(7, first="part 7/29: entries 68 to 78 of the 325 selected")},
       expect=None, rule="impossible record at the checkout's commit: the first line counts 325 entries")
c.case("B12-part-given-twice-in-the-command", replace={3: P(3, arguments=["--part", "2/29", "--part", "3/29"])},
       expect=0, rule="the check takes the last --part")
run = started(R("by-name-1.txt"), [""], START[1])
run.control()
for number in range(1, COUNT + 1):
    run.entry(number)
run.finish()
c.case("B13-empty-word-selects-every-entry", {"by-name-1.txt": run.text()}, base=False,
       expect=1, rule="a run with a word, the empty one, is a run by name: no run without words holds an entry")

# ---------------------------------------------------------------- C. the control
c.case("C01-control-failed", replace={7: P(7, control={"failed": True})}, expect=1, rule="no line of the part; it runs again")
c.case("C02-control-failed-part-ran-again", {"part-07-of-29-again.txt": P(7, "part-07-of-29-again.txt", LATER)},
       replace={7: P(7, control={"failed": True})}, expect=0, rule="tried in the block: exit code 0")
c.case("C03-control-one-test-less", replace={7: P(7, control={"number": 591})}, expect=1, rule="no line of that run counts")
c.case("C04-control-one-test-less-part-ran-again", {"part-07-of-29-again.txt": P(7, "part-07-of-29-again.txt", LATER)},
       replace={7: P(7, control={"number": 591})}, expect=0, rule="tried in the block: exit code 0")
c.case("C05-control-one-test-more", replace={7: P(7, control={"number": 593})}, expect=1, rule="ok and not the number of tests")
c.case("C06-control-without-a-number", replace={7: P(7, control={"number": "?"})}, expect=1, rule="ok and not the number of tests")
c.case("C07-control-marked-for-load", replace={7: P(7, control={"marks": ["load"]})}, expect=0, rule="4.2: a marked control that gives the number does not void its part")
c.case("C08-control-marked-for-a-file", replace={7: P(7, control={"marks": ["file"]})}, expect=0, rule="4.2: the same for a file of the eight names")
c.case("C09-control-without-this-run-line", replace={7: P(7, control={"this_run": False})}, expect=0, rule="no rule asks for the 'this run' line of the control")
c.case("C10-later-killed-line-in-a-run-whose-control-is-short", {"by-name-1.txt": BN([X], control={"number": 591})},
       expect=0, rule="tried in the block: killed, exit code 0")
c.case("C11-survived-then-killed-in-a-run-whose-control-is-short", {"by-name-1.txt": BN([X], control={"number": 591})},
       replace=PX(verdict="SURVIVED"), expect=1, rule="the line of the run again does not count; the entry survived")
c.case("C13-control-failed-entries-all-by-name", {"by-name-1.txt": BN(list(range(LOW7, HIGH7 + 1)))},
       replace={7: P(7, control={"failed": True})},
       expect=0, rule="what is to be dealt with does not change the exit code by itself: the part holds its entries, each is killed by name")
text = P(7)
c.case("C14-control-line-missing", replace={7: "\n".join(line for line in text.split("\n") if "control (no change)" not in line)},
       expect=1, rule="a run without a control has no line that counts")

# ---------------------------------------------------------------- D. marks and 'this run' lines
c.case("D01-killed-in-a-run-marked-for-load", replace=PX(marks=["load"]), expect=1, rule="its line does not count: run again")
c.case("D02-marked-then-killed-by-name", {"by-name-1.txt": BN([X])}, replace=PX(marks=["load"]), expect=0, rule="the later line counts")
c.case("D03-killed-then-killed-in-a-marked-run", {"by-name-1.txt": BN([X], special={X: {"marks": ["load"]}})},
       expect=1, rule="tried in the block: named to run again, exit code 1")
c.case("D04-killed-without-this-run-line", replace=PX(this_run=False), expect=1, rule="a line without its 'this run' line")
c.case("D05-survived-marked-for-load-then-killed", {"by-name-1.txt": BN([X])}, replace=PX(verdict="SURVIVED", marks=["load"]),
       expect=1, rule="3.4 third point: the line SURVIVED counts; reported, no verdict")
c.case("D06-survived-without-this-run-line-then-killed", {"by-name-1.txt": BN([X])}, replace=PX(verdict="SURVIVED", this_run=False),
       expect=1, rule="3.4 third point: reported, no verdict")
c.case("D07-survived-marked-for-a-file-then-killed", {"by-name-1.txt": BN([X])}, replace=PX(verdict="SURVIVED", marks=["file"]),
       expect=0, rule="tried in the block: the first line does not count, killed, exit code 0")
c.case("D08-survived-marked-for-load-and-a-file-then-killed", {"by-name-1.txt": BN([X])}, replace=PX(verdict="SURVIVED", marks=["load", "file"]),
       expect=0, rule="a file, alone or with another reason")
c.case("D09-survived-marked-for-a-gap-then-killed", {"by-name-1.txt": BN([X])}, replace=PX(verdict="SURVIVED", marks=["gap"]),
       expect=1, rule="during a gap the line counts as well: reported")
c.case("D10-survived-without-this-run-line-a-sample-shows-a-file-then-killed", {"by-name-1.txt": BN([X])},
       replace=PX(verdict="SURVIVED", this_run=False, sample_files=["/tmp/pytest.ini"]),
       expect=0, rule="unless a SAMPLE of its run shows a file of the eight names: the line does not count")
c.case("D11-survived-twice", {"by-name-1.txt": BN([X], special={X: {"verdict": "SURVIVED"}})}, replace=PX(verdict="SURVIVED"),
       expect=1, rule="the lines agree: SURVIVED")
c.case("D12-survived", replace=PX(verdict="SURVIVED"), expect=1, rule="line 195")
c.case("D13-broken-then-killed", {"by-name-1.txt": BN([X])}, replace=PX(verdict="BROKEN"),
       expect=1, rule="lines that count differ in their verdicts (the implementer's reading for BROKEN)")
c.case("D14-broken-in-a-marked-run-then-killed", {"by-name-1.txt": BN([X])}, replace=PX(verdict="BROKEN", marks=["load"]),
       expect=0, rule="the line BROKEN does not count; the later line counts")
c.case("D15-killed-then-broken", {"by-name-1.txt": BN([X], special={X: {"verdict": "BROKEN"}})}, expect=1, rule="lines differ; a line BROKEN")
c.case("D16-stale", replace=PX(verdict="STALE"), expect=1, rule="a line STALE: stop and report")
c.case("D17-stale-then-killed", {"by-name-1.txt": BN([X])}, replace=PX(verdict="STALE"), expect=1, rule="lines that count differ")
c.case("D18-killed-then-survived-marked-for-a-file", {"by-name-1.txt": BN([X], special={X: {"verdict": "SURVIVED", "marks": ["file"]}})},
       expect=1, rule="an entry with a line SURVIVED runs again until it has a later line that counts")
c.case("D19-one-line-without-this-run-the-next-marked",
       replace={KX: P(KX, special={X - 1: {"this_run": False}, X: {"marks": ["load"]}})},
       expect=1, rule="each 'this run' line belongs to the line before it, not to the entries in their order")
for mark in ("space", "memory", "oom", "gap", "stall", "file"):
    c.case(f"D20-killed-marked-for-{mark}", replace=PX(marks=[mark]), expect=1, rule="its run is marked")
    c.case(f"D20b-killed-marked-for-{mark}-then-killed", {"by-name-1.txt": BN([X])}, replace=PX(marks=[mark]), expect=0, rule="the later line counts")
for mark in ("space", "memory", "oom", "stall"):
    c.case(f"D21-survived-marked-for-{mark}-then-killed", {"by-name-1.txt": BN([X])}, replace=PX(verdict="SURVIVED", marks=[mark]),
           expect=1, rule="only a file keeps a line SURVIVED from counting: reported")
c.case("D23-survived-marked-for-a-file-then-survived", {"by-name-1.txt": BN([X], special={X: {"verdict": "SURVIVED"}})},
       replace=PX(verdict="SURVIVED", marks=["file"]), expect=1, rule="SURVIVED")
c.case("D24-killed-marked-twice", {"by-name-1.txt": BN([X], special={X: {"marks": ["gap"]}})}, replace=PX(marks=["load"]),
       expect=1, rule="no line counts")
c.case("D25-survived-marked-for-a-file-alone", replace=PX(verdict="SURVIVED", marks=["file"]), expect=1,
       rule="a line SURVIVED that does not count: no verdict, run again")

# ---------------------------------------------------------------- E. the rule of the five tests
two = {"failed": 2, "listed": FIVE[2:4]}
c.case("E01-killed-by-two-of-the-five", replace=PX(**two), expect=1, rule="the first such line is sent back")
c.case("E02-sent-back-then-killed-by-others", {"by-name-1.txt": BN([X])}, replace=PX(**two), expect=0, rule="a later line that does not meet it counts")
c.case("E02b-sent-back-then-killed-by-others-run-again-given-first", {"by-name-1.txt": BN([X])}, replace=PX(**two), order="files-first",
       expect=0, rule="first by time, not by the order of the records")
c.case("E03-sent-back-then-the-same-two", {"by-name-1.txt": BN([X], special={X: two})}, replace=PX(**two),
       expect=1, rule="a later line that meets it as well: reported, no verdict")
c.case("E03b-sent-back-then-the-same-two-run-again-given-first", {"by-name-1.txt": BN([X], special={X: two})}, replace=PX(**two),
       order="files-first", expect=1, rule="reported, whatever the order of the records")
five = {"failed": 5, "listed": FIVE[:4]}
c.case("E04-five-failing-four-listed-of-the-five", replace=PX(**five), expect=1, rule="at most five failing tests, those listed all among the five")
c.case("E04b-five-failing-then-killed-by-others", {"by-name-1.txt": BN([X])}, replace=PX(**five), expect=0, rule="the later line counts")
c.case("E05-five-failing-one-listed-is-another", replace=PX(failed=5, listed=[*FIVE[:3], OTHERS[0]]), expect=0, rule="one listed test is not among the five: the line counts")
c.case("E06-six-failing-four-listed-of-the-five", replace=PX(failed=6, listed=FIVE[:4]), expect=0, rule="more than five failing tests: the line counts")
c.case("E07-first-meets-in-a-marked-run-second-meets", {"by-name-1.txt": BN([X], special={X: two})}, replace=PX(marks=["load"], **two),
       expect=1, rule="the first line is sent back whatever else it shows; the second meets it as well: reported")
c.case("E08-sent-back-second-meets-in-a-marked-run", {"by-name-1.txt": BN([X], special={X: {"marks": ["load"], **two}})}, replace=PX(**two),
       expect=1, rule="a later line that meets it as well: reported")
c.case("E09-sent-back-second-does-not-meet-in-a-marked-run", {"by-name-1.txt": BN([X], special={X: {"marks": ["load"]}})}, replace=PX(**two),
       expect=1, rule="the later line does not count for its mark: run again")
c.case("E10-first-meets-with-3.8.0-then-part-then-by-name",
       {"xdist-3.8.0-1.txt": BN([X], "xdist-3.8.0-1.txt", start=START[1] - 3600, special={X: two}, **ENV380), "by-name-1.txt": BN([X])},
       replace=PX(**two), expect=None, rule="open: is a line of a run with 3.8.0 'the first line of an entry that meets it'?")
c.case("E11-killed-by-others-then-two-of-the-five", {"by-name-1.txt": BN([X], special={X: two})},
       expect=1, rule="the first line that meets it is sent back, and the entry runs again by name")
c.case("E12a-meets-under-a-short-control-then-meets-in-the-part-again",
       {"part-24-of-29-again.txt": P(KX, "part-24-of-29-again.txt", LATER, special={X: two})},
       replace={KX: P(KX, control={"number": 591}, special={X: two})},
       expect=1, rule="sent back or reported: exit code 1 in both readings")
c.case("E12b-meets-under-a-short-control-meets-again-then-killed-by-others",
       {"part-24-of-29-again.txt": P(KX, "part-24-of-29-again.txt", LATER, special={X: two}), "by-name-1.txt": BN([X], start=LATER + 9000)},
       replace={KX: P(KX, control={"number": 591}, special={X: two})},
       expect=1, rule="'whatever else that line shows': the line under the short control was the first; the second is reported")
c.case("E14-killed-by-the-registration-test", replace=PX(failed=1, listed=FIVE[4:]), expect=1, rule="one of the five")
c.case("E15-two-failing-none-listed", replace=PX(failed=2, listed=[]), expect=None, rule="open: no test is listed (cut off between the line and its tests)")
c.case("E16-meets-killed-by-others-meets-again",
       {"by-name-1.txt": BN([X]), "by-name-2.txt": BN([X], "by-name-2.txt", LATER + 3000, special={X: two})}, replace=PX(**two),
       expect=1, rule="any later line that meets it as well: reported")
c.case("E17-sent-back-then-survived", {"by-name-1.txt": BN([X], special={X: {"verdict": "SURVIVED"}})}, replace=PX(**two), expect=1, rule="SURVIVED")
c.case("E18-killed-by-the-four-cases", replace=PX(failed=4, listed=FIVE[:4]), expect=1, rule="the four cases")
c.case("E21-first-meets-in-a-run-of-another-commit",
       {"old-commit.txt": BN([X], "old-commit.txt", start=START[1] - 3600, special={X: two}, commit=OTHER_COMMIT), "by-name-1.txt": BN([X])},
       replace=PX(**two), expect=None, rule="open: a line of another commit as the first that meets it")
c.case("E22-first-meets-under-start-anyway-then-part-then-by-name",
       {"anyway.txt": BN([X], "anyway.txt", start=START[1] - 3600, special={X: two}, anyway=True), "by-name-1.txt": BN([X])},
       replace=PX(**two), expect=1, rule="'whatever else that line shows': the line of the --start-anyway run was the first")
for label, extra in (
    ("no-state-after", {"end": "kill"}), ("state-after-differs", {"after": {"commit": OTHER_COMMIT}}),
    ("package-more", {"pip": PIP_MORE}), ("short-control", {"control": {"number": 591}}),
    ("failing-this-run-line", {"special": {X: {"this_run": False, **two}}}),
):
    special = extra.pop("special", {X: two})
    c.case(f"E25-first-meets-in-a-run-{label}-then-part-then-by-name",
           {"early.txt": BN([X], "early.txt", start=START[1] - 3600, special=special, **extra), "by-name-1.txt": BN([X])},
           replace=PX(**two), expect=None if label == "package-more" else 1,
           rule="'whatever else that line shows': the early line was the first that meets the rule; the line of the part is reported")
c.case("E23-two-of-the-five-and-one-other-listed", replace=PX(failed=3, listed=[*FIVE[:2], OTHERS[0]]), expect=0, rule="not all listed are among the five")
c.case("E24-survived-then-two-of-the-five", {"by-name-1.txt": BN([X], special={X: two})}, replace=PX(verdict="SURVIVED"),
       expect=1, rule="SURVIVED counts; the later line is sent back")

# ---------------------------------------------------------------- F. the states
c.case("F01-state-after-of-another-commit", replace={7: P(7, after={"commit": OTHER_COMMIT})}, expect=1, rule="no line of the run counts: report")
c.case("F02-state-after-tree-not-clean", replace={7: P(7, after={"status": [" M src/pytest_waves/plugin.py"]})}, expect=1, rule="no line counts")
c.case("F03-state-after-another-python-path", replace={7: P(7, after={"python": "/usr/bin/python3"})}, expect=1, rule="another Python than its state before")
c.case("F03b-state-after-another-python-version", replace={7: P(7, after={"version": "3.15.3"})}, expect=1, rule="another Python")
c.case("F04-state-after-another-pip-list", replace={7: P(7, after={"pip": PIP_MORE})}, expect=1, rule="another pip list")
killed7 = P(7, stop_after=72, end="kill")
rest7 = list(range(73, HIGH7 + 1))
c.case("F05-killed-no-state-after", replace={7: killed7}, expect=1, rule="no line counts until the --state form has written the state")
c.case("F06-killed-state-form-rest-by-name", {"by-name-1.txt": BN(rest7)},
       replace={7: killed7 + state_alone(R(part_name(7)), START[8] - 30, directories=["/tmp/tmpq3x9l2ab"])},
       expect=0, rule="the --state form writes the state; the entries without a line run by name")
c.case("F06b-killed-state-form", replace={7: killed7 + state_alone(R(part_name(7)), START[8] - 30, directories=["/tmp/tmpq3x9l2ab"])},
       expect=1, rule="the entries of the part that have no line run by name")
c.case("F07-killed-state-form-shows-another-commit", {"by-name-1.txt": BN(rest7)},
       replace={7: killed7 + state_alone(R(part_name(7)), START[8] - 30, commit=OTHER_COMMIT)},
       expect=1, rule="the state after differs: no line of the run counts")
cut7 = P(7, stop_after=72, end="cut")
c.case("F08-cut-off-with-its-state-rest-by-name", {"by-name-1.txt": BN(rest7)}, replace={7: cut7}, expect=0, rule="line 196; one directory is the part's own")
c.case("F09-state-after-with-a-process-of-a-check",
       replace={7: P(7, after={"processes": ["4242 /root/pytest-waves-check/env/bin/python -m pytest --no-waves -q -p no:cacheprovider --tb=no -rfE /root/pytest-waves-check/clone/tests"]})},
       expect=0, rule="named with a report; no rule voids the lines")
c.case("F10-state-after-with-a-directory-of-a-check", replace={7: P(7, after={"directories": ["/tmp/tmpzzzz"]})}, expect=0, rule="named; the exit code does not change")
c.case("F11-cut-off-without-state-then-state-form-rest-by-name", {"by-name-1.txt": BN(rest7)},
       replace={7: P(7, stop_after=72, end="cut-no-state") + state_alone(R(part_name(7)), START[8] - 30, directories=["/tmp/tmpq3x9l2ab"])},
       expect=0, rule="the --state form after a cut-off whose state was cut off as well")
c.case("F11b-cut-off-without-state", {"by-name-1.txt": BN(rest7)}, replace={7: P(7, stop_after=72, end="cut-no-state")},
       expect=1, rule="no state after: no line counts")
c.case("F12-cut-off-state-with-two-directories", {"by-name-1.txt": BN(rest7)},
       replace={7: P(7, stop_after=72, end="cut", after={"directories": ["/tmp/tmpaaaa", "/tmp/tmpq3x9l2ab"]})},
       expect=0, rule="named; the exit code does not change")
c.case("F13-killed-state-form-in-another-record", {"state.txt": state_alone(R("state.txt"), START[8] - 30), "by-name-1.txt": BN(rest7)},
       replace={7: killed7}, expect=1, rule="the state is not in the record of the run: the run has no state after")
c.case("F14-killed-state-form-with-another-label", {"by-name-1.txt": BN(rest7)},
       replace={7: killed7 + state_alone(R(part_name(7)), START[8] - 30, "after", directories=["/tmp/tmpq3x9l2ab"])},
       expect=None, rule="open: the label of the --state form is free")
c.case("F15-state-before-shows-a-file-and-the-part-ran", replace={7: P(7, before={"files": ["/tmp/tox.ini"]})},
       expect=None, rule="impossible record: 'started from a state as required' would void it")
c.case("F16-part-started-with-start-anyway", replace={5: P(5, anyway=True)}, expect=1, rule="a part started with --start-anyway does not count for a full check")
c.case("F16b-part-started-with-start-anyway-entries-by-name", {"by-name-1.txt": BN(list(range(45, 57)))}, replace={5: P(5, anyway=True)},
       expect=None, rule="open: does a part that was started with --start-anyway hold its entries?")
refused = Run(R(part_name(7)), ["--part", "7/29"], START[7] - 120)
refused.before(status=["?? notes.txt"]).refuse("the tree is not clean")
c.case("F17-refused-then-started", replace={7: refused.text() + P(7)}, expect=0, rule="a start that was refused holds nothing and voids nothing")
full7 = P(7)
head, _, tail = full7.rpartition("\n    variables of the list")
c.case("F18-record-ends-in-the-middle-of-the-state-after", replace={7: head.rsplit("\n", 20)[0] + "\n"},
       expect=None, rule="open (1 or 2, never 0): the state after is cut inside its pip list")
c.case("F19-run-of-a-header-alone", {"killed-at-once.txt": Run(R("killed-at-once.txt"), ["--part", "7/29"], LATER).header().text()},
       expect=0, rule="a run that was killed before its state before holds nothing")
c.case("F20-cut-off-with-its-state-and-the-state-form", {"by-name-1.txt": BN(rest7)},
       replace={7: cut7 + state_alone(R(part_name(7)), START[8] - 30, directories=["/tmp/tmpq3x9l2ab"])},
       expect=0, rule="a state alone after a run that has its state is a state alone")
c.case("F21-killed-then-another-run-then-the-state-form",
       replace={7: killed7 + by_name(R(part_name(7)), rest7, LATER).text()
                + state_alone(R(part_name(7)), LATER + 4000, directories=["/tmp/tmpq3x9l2ab"])},
       expect=1, rule="the state form after another run does not show the state after the killed part")
c.case("F22-killed-then-state-of-another-commit-then-a-good-state", {"by-name-1.txt": BN(rest7)},
       replace={7: killed7 + state_alone(R(part_name(7)), START[8] - 40, commit=OTHER_COMMIT) + state_alone(R(part_name(7)), START[8] - 20)},
       expect=1, rule="the first state after the run shows another commit")
c.case("F24-state-alone-beside", {"state.txt": state_alone(R("state.txt"), LATER, "a look")}, expect=0, rule="a state alone changes nothing")
c.case("F25-survived-then-killed-under-start-anyway", {"by-name-1.txt": BN([X], anyway=True)}, replace=PX(verdict="SURVIVED"),
       expect=1, rule="the run again does not count")
c.case("F26-state-after-with-a-file-of-the-eight-names", replace={7: P(7, after={"files": ["/tmp/setup.cfg"]})},
       expect=0, rule="named, to remove; no sample of a run showed it")
c.case("F27-cut-off-state-tree-not-clean", {"by-name-1.txt": BN(rest7)}, replace={7: P(7, stop_after=72, end="cut", after={"status": ["?? x.txt"]})},
       expect=1, rule="a tree that is not clean in the state after")
c.case("F28-state-before-of-a-part-incomplete",
       replace={7: "\n".join(line for line in full7.split("\n") if not line.startswith("    started with --start-anyway"))},
       expect=None, rule="impossible record: the state before lacks the line of --start-anyway")

# ---------------------------------------------------------------- G. versions and commits
c.case("G01-entries-of-the-versions-with-3.8.0", {"xdist-3.8.0-1.txt": BN([117, 119], "xdist-3.8.0-1.txt", **ENV380)},
       expect=0, rule="a run with 3.8.0 is listed apart")
c.case("G02-entry-survives-with-3.8.0", {"xdist-3.8.0-1.txt": BN([117], "xdist-3.8.0-1.txt", special={117: {"verdict": "SURVIVED"}}, **ENV380)},
       expect=0, rule="the lines with 3.8.0 do not count for the verdict that the full check needs")
c.case("G03-part-ran-with-3.8.0", replace={7: P(7, **ENV380)}, expect=1, rule="its lines are listed apart: the entries have no verdict")
c.case("G04-run-by-name-with-a-package-more", {"by-name-1.txt": BN([X], pip=PIP_MORE)}, expect=0, rule="no line of it counts, reported; the lines of the part stand")
c.case("G04b-part-with-a-package-more", replace={7: P(7, pip=PIP_MORE)}, expect=1, rule="no line of it counts")
c.case("G05-part-with-another-python-version", replace={7: P(7, version="3.15.3")}, expect=1, rule="another version of Python")
c.case("G06-part-of-another-commit", replace={7: P(7, commit=OTHER_COMMIT)}, expect=1, rule="listed apart, no verdict")
c.case("G08-first-part-with-3.8.0", replace={1: P(1, **ENV380)}, expect=1, rule="the part that started first is the measure: every other run differs from it")
notice = [*PIP, "", "[notice] A new release of pip is available: 26.3 -> 26.4", "[notice] To update, run: python -m pip install --upgrade pip"]
c.case("G09-pip-notice-in-one-state-after", replace={7: P(7, after={"pip": notice})}, expect=1,
       rule="by the letter another pip list: pip writes the notice of a new release into the output of pip list")
c.case("G09b-pip-notice-from-part-8-on", replace={k: P(k, pip=notice) for k in range(8, PARTS + 1)}, expect=1,
       rule="by the letter neither the pip list of the first part nor 3.8.0 alone")
c.case("G10-part-1-with-start-anyway-then-again", {"part-01-of-29-again.txt": P(1, "part-01-of-29-again.txt", LATER)}, replace={1: P(1, anyway=True)},
       expect=0, rule="the second run of the part counts")
refused = Run(R("part-01-of-29-first-try.txt"), ["--part", "1/29"], START[1] - 600, pip=PIP_MORE)
refused.before(status=["?? notes.txt"]).refuse("the tree is not clean")
c.case("G12-refused-start-with-another-pip-list-first", {"part-01-of-29-first-try.txt": refused.text()}, order="files-first",
       expect=0, rule="a start that was refused is no part that started")
c.case("G14-survived-then-killed-with-3.8.0", {"xdist-3.8.0-1.txt": BN([X], "xdist-3.8.0-1.txt", **ENV380)}, replace=PX(verdict="SURVIVED"),
       expect=1, rule="SURVIVED with the versions of the check")
c.case("G15-run-with-xdist-3.7.0", {"by-name-1.txt": BN([X], pip=[line.replace("3.9.0", "3.7.0") if line.startswith("pytest-xdist") else line for line in PIP])},
       expect=0, rule="not 3.8.0: no line of it counts, reported")
c.case("G17-run-with-3.8.0-and-a-package-more", {"by-name-1.txt": BN([X], pip=[line.replace("3.9.0", "3.8.0") if line.startswith("pytest-xdist") else line for line in PIP_MORE])},
       expect=0, rule="not 3.8.0 alone: no line of it counts, reported")
c.case("G18-killed-then-survived-with-a-package-more", {"by-name-1.txt": BN([X], special={X: {"verdict": "SURVIVED"}}, pip=PIP_MORE)},
       expect=None, rule="open: a line SURVIVED of a run of which no line counts for its versions")
c.case("K01-parts-1-to-10-of-another-commit", replace={k: P(k, commit=OTHER_COMMIT) for k in range(1, 11)},
       expect=1, rule="a check of two commits is closed by hand")
c.case("K02-all-of-another-commit", replace={k: P(k, commit=OTHER_COMMIT) for k in range(1, PARTS + 1)}, expect=1, rule="no run of the checkout's commit")

# ---------------------------------------------------------------- H. names and parsing
text = P(7)
extra_line = "killed    an entry that the list does not have: tests failed: 7"
lines7 = text.split("\n")
index = next(i for i, line in enumerate(lines7) if " killed, " in line and "SURVIVED" in line)
stamp = lines7[index][:20]
c.case("H01-name-that-the-list-lacks", replace={7: "\n".join([*lines7[:index], f"{stamp} {extra_line}", f"{stamp} this run: 360 s, 26 samples at most 15.1 s apart, load at most 1.50, waited for a processor 0.3 s, memory available at least 8000 MB, out-of-memory kills 0, temporary directory at least 3700 MB free, configuration files: none", *lines7[index:]])},
       expect=1, rule="no line of a run of the checkout's commit has a name that the list lacks")
c.case("H01b-name-that-the-list-lacks-with-3.8.0", {"xdist-3.8.0-1.txt": BN([117], "xdist-3.8.0-1.txt", **ENV380).replace(NAMES[116] + ": tests failed", "a name of no entry: tests failed")},
       expect=1, rule="by the letter: a run of the checkout's commit, whatever its versions")
for label, extra in (
    ("short-control", {"control": {"number": 591}}), ("start-anyway", {"anyway": True}), ("no-state-after", {"end": "kill"}),
    ("package-more", {"pip": PIP_MORE}),
):
    c.case(f"H01d-name-that-the-list-lacks-in-a-run-{label}",
           {"by-name-1.txt": BN([117], **extra).replace(NAMES[116] + ": tests failed", "a name of no entry: tests failed")},
           expect=1, rule="by the letter: no line of a run of the checkout's commit has a name that the list lacks")
c.case("H01c-name-that-the-list-lacks-in-another-commit", {"old.txt": BN([117], "old.txt", commit=OTHER_COMMIT).replace(NAMES[116] + ": tests failed", "a name of no entry: tests failed")},
       expect=0, rule="not a run of the checkout's commit")
tricky = [
    "FAILED tests/test_order.py::test_waves_run_in_the_order_of_their_names[sequential] - assert 1 == 2",
    "ERROR tests/test_stop.py::test_stop_reaches_the_group[parallel] - RuntimeError: killed    by: tests failed: 3",
    "            tests/test_registration.py::test_plugin_can_be_blocked_by_its_name",
    "",
    "ok",
    "killed",
    "SURVIVED  ",
    "!!!!!!!!!!!!!!!!!!!! Interrupted: 2 errors during collection !!!!!!!!!!!!!!!!!!!!",
    "2 failed, 3 errors in 12.01s",
]
c.case("H02-broken-with-output-that-looks-like-lines", {"by-name-1.txt": BN([X])}, replace=PX(verdict="BROKEN", output=tricky),
       expect=1, rule="BROKEN then killed: reported; the lines after BROKEN are pytest's output")
c.case("H02b-broken-in-a-marked-run-with-such-output-then-killed", {"by-name-1.txt": BN([X])}, replace=PX(verdict="BROKEN", marks=["load"], output=tricky),
       expect=0, rule="the output of pytest after a line BROKEN changes nothing")
c.case("H03-control-failed-with-such-output-part-ran-again", {"part-07-of-29-again.txt": P(7, "part-07-of-29-again.txt", LATER)},
       replace={7: P(7, control={"failed": True, "output": tricky})}, expect=0, rule="the output of pytest after a control that failed changes nothing")
c.case("H06-empty-file-beside", {"empty.txt": ""}, expect=None, rule="open: an empty file is no record (2) or holds no run (0)")
c.case("H07-binary-file-beside", {"binary.txt": bytes(range(256)) * 8}, expect=2, rule="a file that is no record")
c.case("H08-missing-file-beside", records=[c.base_path(k) for k in range(1, PARTS + 1)] + [str(CASES / "no-such-record.txt")], expect=2, rule="a record that it cannot read")
c.case("H08b-directory-beside", records=[c.base_path(k) for k in range(1, PARTS + 1)] + [str(CASES / "_base")], expect=2, rule="a record that it cannot read")
newline_process = ["4242 /usr/bin/python3 -c ", "import time", "time.sleep(100) # tests/mutation_check.py"]
c.case("H10-process-with-newlines-in-a-state-after", replace={7: P(7, after={"processes": newline_process})},
       expect=0, rule="the command line of a process can hold newlines: the state continues over them")
c.case("H11-pip-notice-in-every-state", replace={k: P(k, pip=notice) for k in range(1, PARTS + 1)}, expect=0,
       rule="the pip list is the same everywhere, with an empty line and the notice in it")
c.case("H12-record-with-crlf", replace={7: P(7).replace("\n", "\r\n")}, expect=None, rule="open: line ends of another system")
c.case("H13-record-with-bom", replace={1: "﻿" + P(1)}, expect=None, rule="open")
c.case("H14-entry-114-survived-115-killed", replace={11: P(11, special={114: {"verdict": "SURVIVED"}})}, expect=1,
       rule="the name of 114 is the beginning of that of 115: each line belongs to its own entry")
c.case("H14b-entry-115-survived-114-killed", replace={11: P(11, special={115: {"verdict": "SURVIVED"}})}, expect=1, rule="the same, the other way")
c.case("H14c-entry-114-survived-then-run-by-its-name",
       {"by-name-1.txt": BN([114, 115], words=[NAMES[113]])}, replace={11: P(11, special={114: {"verdict": "SURVIVED"}})},
       expect=1, rule="reported: SURVIVED and killed")
c.case("H16-record-without-its-first-line", replace={7: P(7).split("\n", 1)[1]}, expect=2, rule="a file that is no record")
c.case("H18-time-that-is-none", replace={7: P(7).replace(utc(START[7] + 361), "2026-13-45T25:61:61Z")}, expect=2, rule="a record that it cannot read")
c.case("H20-check-killed-by-signal-exit-code-minus-9", {"by-name-1.txt": BN(list(range(74, HIGH7 + 1)))},
       replace={7: P(7, stop_after=73, finish={"exit_code": -9, "counts": False})},
       expect=0, rule="the check was killed (exit code -9), the state after is there: its lines count, the rest by name")
c.case("H22-output-with-form-feed-and-line-separators", {"part-07-of-29-again.txt": P(7, "part-07-of-29-again.txt", LATER)},
       replace={7: P(7, control={"failed": True, "output": ["FAILED tests/test_x.py::test_a - assert 'a\x0cb' == 'a\x85b c'", "1 failed in 3s"]})},
       expect=0, rule="a line of pytest's output can hold characters that split lines elsewhere")
c.case("H26-killed-line-of-three-digits-and-long-names", replace=PX(failed=137), expect=0, rule="137 failing tests")
c.case("M02-killed-then-survived-in-a-run-whose-control-is-short", {"by-name-1.txt": BN([X], special={X: {"verdict": "SURVIVED"}}, control={"number": 591})},
       expect=1, rule="3.10: an entry with a line SURVIVED runs again until it has a later line that counts")
c.case("M03a-killed-then-survived-in-a-run-without-a-state-after", {"by-name-1.txt": BN([X], special={X: {"verdict": "SURVIVED"}}, end="kill")},
       expect=1, rule="an entry with a line SURVIVED runs again until it has a later line that counts")
c.case("M03b-killed-then-survived-under-start-anyway", {"by-name-1.txt": BN([X], special={X: {"verdict": "SURVIVED"}}, anyway=True)},
       expect=1, rule="an entry with a line SURVIVED runs again until it has a later line that counts")
c.case("M03d-killed-then-survived-in-a-run-whose-state-after-differs", {"by-name-1.txt": BN([X], special={X: {"verdict": "SURVIVED"}}, after={"commit": OTHER_COMMIT})},
       expect=1, rule="an entry with a line SURVIVED runs again until it has a later line that counts")
c.case("M03e-killed-then-broken-in-a-run-whose-control-is-short", {"by-name-1.txt": BN([X], special={X: {"verdict": "BROKEN"}}, control={"number": 591})},
       expect=1, rule="an entry with a line BROKEN runs again until it has a later line that counts")
c.case("M04-part-ran-again-and-was-cut-off-after-its-control",
       {"part-07-of-29-again.txt": P(7, "part-07-of-29-again.txt", LATER, special={n: None for n in range(LOW7, HIGH7 + 1)}, end="cut")},
       expect=None, rule="open: 'the entries of a part that have no line' when the entries have earlier lines that count")
c.case("M05-run-by-name-cut-off-before-its-control",
       {"by-name-1.txt": by_name(R("by-name-1.txt"), [X], LATER, control=False, end="cut").text()}, expect=0, rule="nothing changes")
c.case("M10-line-of-one-entry-missing-in-a-part-that-ended", replace={7: P(7, special={70: None})},
       expect=1, rule="entry 70 has no line")
c.case("I01-marked-then-killed-by-name-given-first", {"by-name-1.txt": BN([X])}, replace=PX(marks=["load"]), order="files-first",
       expect=0, rule="later by time, not by the order of the records")
c.case("I02-killed-and-survived-in-the-same-second", {"by-name-1.txt": BN([X], start=START[KX] + 1, special={X: {"verdict": "SURVIVED", "took": 360 * (X - bounds(KX, PARTS)[0] + 1) - 1}})},
       expect=1, rule="lines that count differ, whatever their order")
c.case("I04-survived-by-name-before-the-part", {"by-name-1.txt": BN([X], start=START[1] - 3600, special={X: {"verdict": "SURVIVED"}})},
       order="files-first", expect=1, rule="lines that count differ")
c.case("I05-killed-by-name-before-the-part-marked-in-the-part", {"by-name-1.txt": BN([X], start=START[1] - 3600)}, replace=PX(marks=["load"]),
       expect=1, rule="the later line does not count: run again")
c.case("L01-state-alone-only", {"state.txt": state_alone(R("state.txt"), LATER, "a look")}, base=False, expect=1, rule="no run holds an entry")
c.case("L02-refused-only", {"refused.txt": refused.text()}, base=False, expect=1, rule="no run holds an entry")
c.case("L03-by-name-only", {"by-name-1.txt": BN([X])}, base=False, expect=1, rule="the records hold no part")


# ---------------------------------------------------------------- N. after the first comparison
c.case("N01-survived-no-this-run-the-sample-at-the-line-before-shows-a-file-then-killed", {"by-name-1.txt": BN([X])},
       replace={KX: P(KX, special={X - 1: {"marks": ["file"], "line_files": ["/tmp/pytest.ini"]}, X: {"verdict": "SURVIVED", "this_run": False}})},
       expect=None, rule="the first sample of its run is the one at the line before; entry 264 is marked and has no later line: exit code 1 in any reading")
c.case("N01b-the-same-and-entry-264-by-name-as-well", {"by-name-1.txt": BN([X - 1, X])},
       replace={KX: P(KX, special={X - 1: {"marks": ["file"], "line_files": ["/tmp/pytest.ini"]}, X: {"verdict": "SURVIVED", "this_run": False}})},
       expect=0, rule="a sample of its run, the one at the line before, shows a file: the line SURVIVED does not count")
c.case("N02-survived-no-this-run-the-sample-at-its-line-shows-a-file-then-killed", {"by-name-1.txt": BN([X])},
       replace=PX(verdict="SURVIVED", this_run=False, line_files=["/tmp/pytest.ini"]),
       expect=0, rule="a sample of its run, the one at its line, shows a file: the line does not count")
c.case("N03-killed-marked-with-a-reason-that-is-new", replace=PX(this_run_text="360 s, 26 samples at most 15.1 s apart, load at most 1.50, waited for a processor 0.3 s, memory available at least 8000 MB, out-of-memory kills 0, temporary directory at least 3700 MB free, configuration files: none; DOES NOT COUNT: a reason of a later version of the script"),
       expect=1, rule="a run that the script marked, whatever the reason")
c.case("N04-survived-marked-with-a-reason-that-is-new-then-killed", {"by-name-1.txt": BN([X])},
       replace=PX(verdict="SURVIVED", this_run_text="360 s, 26 samples at most 15.1 s apart, load at most 1.50, waited for a processor 0.3 s, memory available at least 8000 MB, out-of-memory kills 0, temporary directory at least 3700 MB free, configuration files: none; DOES NOT COUNT: a reason of a later version of the script"),
       expect=1, rule="no file among the reasons: the line SURVIVED counts, reported")
head7 = started(R(part_name(7)), ["--part", "7/29"], START[7]).text()
c.case("N05-part-killed-before-its-first-line-state-form-entries-by-name",
       {"by-name-1.txt": BN(list(range(LOW7, HIGH7 + 1)))},
       replace={7: head7 + state_alone(R(part_name(7)), START[7] + 30)},
       expect=None, rule="open: does a part without its first line hold its entries?")
c.case("N06-state-before-tree-not-clean-and-the-part-ran", replace={7: P(7, before={"status": ["?? notes.txt"]}, after={"status": []})},
       expect=None, rule="impossible record: not started from a state as required")
c.case("N07-copy-of-a-killed-record-and-the-record-with-its-state",
       {"copy-before-state.txt": killed7, "by-name-1.txt": BN(rest7)},
       replace={7: killed7 + state_alone(R(part_name(7)), START[8] - 30, directories=["/tmp/tmpq3x9l2ab"])},
       expect=None, rule="the same run in two files, once without its state")
c.case("N08-record-holds-the-same-run-twice", replace={7: P(7) + P(7)}, expect=None, rule="the same run twice in one file")
c.case("N09-two-of-the-five-none-listed-cut-off-with-state-rest-by-name",
       {"by-name-1.txt": BN(list(range(X + 1, bounds(KX, PARTS)[1] + 1)))},
       replace={KX: P(KX, special={X: {"failed": 2, "listed": []}}, stop_after=X, end="cut")},
       expect=None, rule="open: the part was cut off between the line killed and its failing tests")

# ---------------------------------------------------------------- R. after reading the script
text = BN([X])
cut = text[: text.index("command: ") + len("command: ") + 150]
assert cut.count("'") % 2 == 1, cut[-80:]
c.case("R01-record-ends-inside-the-command-of-a-run-by-name", {"by-name-1.txt": cut}, expect=None,
       rule="a record that it cannot read: exit code 2 (or the run holds nothing); never a traceback")
c.case("R01b-the-same-with-the-line-ended", {"by-name-1.txt": cut + "\n"}, expect=None,
       rule="a record that it cannot read: exit code 2; never a traceback")
c.case("R02-output-line-that-begins-like-the-exit-code", {"part-07-of-29-again.txt": P(7, "part-07-of-29-again.txt", LATER)},
       replace={7: P(7, control={"failed": True, "output": ["exit code: 1 (see above)", "1 failed in 3s"]})},
       expect=0, rule="a line of pytest's output after a control that failed is no line of the script")
c.case("R02b-output-line-that-begins-like-a-cut-off", {"part-07-of-29-again.txt": P(7, "part-07-of-29-again.txt", LATER)},
       replace={7: P(7, control={"failed": True, "output": ["cut off by signal handler", "1 failed in 3s"]})},
       expect=0, rule="a line of pytest's output after a control that failed is no line of the script")
twice = Run(R(part_name(7)), ["--part", "7/29"], START[7] - 120)
twice.before(directories=["/tmp/tmpold"]).refuse("a directory of a check: /tmp/tmpold")
c.case("R03-start-refused-twice-in-one-second", replace={7: twice.text() + twice.text() + P(7)}, expect=0,
       rule="two starts of one command in one second are two runs; a start that was refused changes nothing")
c.case("R04-state-form-twice-in-one-second", {"by-name-1.txt": BN(rest7)},
       replace={7: killed7 + state_alone(R(part_name(7)), START[8] - 30, directories=["/tmp/tmpq3x9l2ab"]) * 2},
       expect=0, rule="the --state form run twice in one second writes two states; the first is the state after")
full7 = P(7)
head_of_after = full7[: full7.rindex("    variables of the list that are set")]
c.case("R05-state-after-ends-after-its-pip-list", replace={7: head_of_after}, expect=None,
       rule="open (1 or 2, not 0): the state after lacks its files, directories and processes")
c.case("R06-run-of-the-whole-list-after-a-run-with-3.8.0",
       {"xdist-3.8.0-1.txt": BN([117], "xdist-3.8.0-1.txt", start=START[1] - 3600, **ENV380), "whole.txt": whole(R("whole.txt"), START[1]).text()},
       base=False, expect=0, rule="open: is a run of the whole list 'the part that started first'?")
c.case("R07-output-line-that-begins-like-a-refusal",
       {"by-name-1.txt": BN([X - 1, X], special={X - 1: {"verdict": "BROKEN", "output": ["start refused by the server", ""]}, X: {"verdict": "SURVIVED"}})},
       expect=1, rule="BROKEN and SURVIVED after killed: both entries are reported; the output of pytest is no line of the script")
c.case("R12-name-that-continues-a-name-of-the-list",
       replace={KX: P(KX).replace(NAMES[X - 1] + ": tests failed", NAMES[X - 2] + ": and more: tests failed")},
       expect=1, rule="entry 265 has no line, and a line has a name that the list lacks")
c.case("I03a-killed-by-others-and-two-of-the-five-in-one-second-part-first",
       {"by-name-1.txt": BN([X], start=START[KX] + 1, special={X: {"took": 360 * (X - bounds(KX, PARTS)[0] + 1) - 1}})},
       replace=PX(**two), expect=None, rule="open: two lines of one second have no order by time")
c.case("I03b-the-same-run-by-name-first",
       {"by-name-1.txt": BN([X], start=START[KX] + 1, special={X: {"took": 360 * (X - bounds(KX, PARTS)[0] + 1) - 1}})},
       replace=PX(**two), order="files-first", expect=None, rule="open: two lines of one second have no order by time")

# ---------------------------------------------------------------- Q. the remaining ideas of the brief, and combinations
c.case("Q01-part-ran-twice-killed-then-survived", {"part-07-of-29-again.txt": P(7, "part-07-of-29-again.txt", LATER, special={70: {"verdict": "SURVIVED"}})},
       expect=1, rule="both controls pass; the lines of entry 70 differ: reported, no verdict")
c.case("Q01b-part-ran-twice-survived-then-killed", {"part-07-of-29-again.txt": P(7, "part-07-of-29-again.txt", LATER)},
       replace={7: P(7, special={70: {"verdict": "SURVIVED"}})}, expect=1, rule="reported, no verdict")
last = P(PARTS)
c.case("Q02a-last-line-without-its-end", replace={PARTS: last[:-1]}, expect=None, rule="open: the record is whole but for its last newline")
c.case("Q02b-last-line-of-the-state-after-cut", replace={PARTS: last[: -len("ne\n")]}, expect=None,
       rule="open (not 0 by a strict reading): the last line of the state after is cut, 'processes ...: no'")
sixteen = P(KX, special={X: {"failed": 16}})
at_line = sixteen.index(NAMES[X - 1] + ": tests failed: 16") + len(NAMES[X - 1] + ": tests failed: 1")
c.case("Q02c-record-ends-inside-the-number-of-failing-tests", {"by-name-1.txt": BN(list(range(X + 1, bounds(KX, PARTS)[1] + 1)))},
       replace={KX: sixteen[:at_line]}, expect=None,
       rule="the line reads 'tests failed: 1' where the check wrote 16; the run has no state after, so no line of it counts: 1 or 2, never 0")
c.case("Q02d-the-same-and-the-state-form", {"by-name-1.txt": BN(list(range(X + 1, bounds(KX, PARTS)[1] + 1)))},
       replace={KX: sixteen[:at_line] + state_alone(R(part_name(KX)), START[KX + 1] - 30)}, expect=None,
       rule="the --state form appends to the cut line: the record cannot be read (2), or the cut line has no 'this run' line (1); never 0")
head7 = P(7)
c.case("Q03-record-ends-in-the-state-before", replace={7: head7[: head7.index("    git status")]}, expect=2, rule="a record that it cannot read")
c.case("Q04-killed-and-the-state-form-after-the-last-part", {"by-name-1.txt": BN(rest7, start=LATER + 3000)},
       replace={7: killed7 + state_alone(R(part_name(7)), LATER, directories=["/tmp/tmpq3x9l2ab"])},
       expect=0, rule="by the letter: the --state form has written the state (the procedure says before anything else is done)")
c.case("Q08-first-part-is-a-trial-with-start-anyway-and-another-pip-list",
       {"trial.txt": part(R("trial.txt"), 1, PARTS, START[1] - 9000, anyway=True, pip=PIP_MORE, before={"status": ["?? x.txt"]}, after={"status": ["?? x.txt"]}).text()},
       order="files-first", expect=None, rule="open: is a part started with --start-anyway 'the part that started first'?")
c.case("Q12-run-by-name-cut-off-before-the-line-of-an-entry-that-is-killed",
       {"by-name-1.txt": BN([X], special={X: None}, end="cut")}, expect=None,
       rule="open: an entry whose run by name has no line of it, while its line in the part counts")
c.case("Q13-part-refused-for-its-first-part-option-all-entries-by-name",
       {"odd.txt": by_name(R("odd.txt"), [], START[7], arguments=["--part", "0/5", "--part", "7/29"], control=False,
                           first="--part takes K/N with 1 <= K <= N, not '0/5'", finish={"exit_code": 1, "counts": False}).text(),
        "by-name-1.txt": BN(list(range(LOW7, HIGH7 + 1)))},
       drop=[7], expect=1, rule="the implementer's decision: a --part that the check refuses holds no entries")

# ---------------------------------------------------------------- S. found by fuzz.py
c.case("S01-killed-then-sent-back-in-a-marked-run-then-a-line-under-a-short-control",
       {"by-name-1.txt": BN([X], special={X: {"marks": ["load"], **two}}),
        "by-name-2.txt": BN([X], "by-name-2.txt", LATER + 3000, control={"number": 591})},
       expect=1, rule="the marked line has no later line that counts: run again by name (3.10); that the rule of the five "
                      "tests sends the same line back, and that the entry ran again, does not take the mark away")
c.case("S01b-the-same-without-this-run-line",
       {"by-name-1.txt": BN([X], special={X: {"this_run": False, **two}}),
        "by-name-2.txt": BN([X], "by-name-2.txt", LATER + 3000, control={"number": 591})},
       expect=1, rule="the line without its 'this run' line has no later line that counts: run again by name")
c.case("S01c-killed-then-killed-in-a-marked-run-then-a-line-under-a-short-control",
       {"by-name-1.txt": BN([X], special={X: {"marks": ["load"]}}),
        "by-name-2.txt": BN([X], "by-name-2.txt", LATER + 3000, control={"number": 591})},
       expect=1, rule="the same without the rule of the five tests: the marked line has no later line that counts")
c.case("S01d-killed-then-sent-back-then-a-line-under-a-short-control",
       {"by-name-1.txt": BN([X], special={X: two}),
        "by-name-2.txt": BN([X], "by-name-2.txt", LATER + 3000, control={"number": 591})},
       expect=0, rule="sent back until the entry has run again, whatever that line shows; the first line counts")

if __name__ == "__main__":
    print(f"{len(c.made)} cases written below {CASES}")
