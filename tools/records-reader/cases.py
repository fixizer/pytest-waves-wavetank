#!/usr/bin/env python3
"""The cases of the differential test of 322bc21: ``python -B cases.py`` writes them below cases/ (see gen.py, diff.py).

The 416 cases of the review of e8d91e0 are kept, with their expectations brought to the user's decisions 4.1 to 4.8 of
2026-12-16 and the corrections 2.5 to 2.8 (e8d91e0-followup.txt): AB07 lists nothing for part 7 (4.1); the AA cases
are reported (4.2); AE02a/b give 0 by the implementer's last key (2.5); AH01 and AQ04 give 1 (4.6); AJ03, AP04 and
AQ03 give 2 (2.8 (a) to (c)); AL-emptydist and AL-buildpycache give 2 (4.4).  The groups BA to BH are new for
322bc21.  What follows is the docstring of the round of e8d91e0.


Each case has the exit code that the rules give by the reviewer's reading (``expect``), or None where the rules
leave it open, and the rule in a sentence (block items of ea6c291-followup.txt, plan lines of e8d91e0).  X is entry
265, whose name has ``: ``, ``"`` and ``'``.  The 310 cases of the review of ea6c291 are kept, in form 4 and with
their expectation brought to the rules of the block of ea6c291 (D31, W11, Z07a/b, I03a/b changed; W04 is now a record
of form 3); the groups AA to AN are new for e8d91e0.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gen import *  # noqa: F401,F403,E402
from gen import (  # noqa: E402
    CASES, COUNT, CUT, END, ENV, ENV_380, FIVE, GIVEN, HEAD, MARKS, NAMES, OTHER_COMMIT, OTHERS, PARTS, PIP, PIP_380,
    PIP_MORE, REPO, START, Cases, Run, bounds, by_name, cut_text, holder, part, part_name, record_path, started,
    state_alone, utc, whole,
)

HERE = Path(__file__).resolve().parent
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


two = {"failed": 2, "listed": FIVE[2:4]}
five = {"failed": 5, "listed": FIVE[:4]}

# ---------------------------------------------------------------- A. the base and the order of the records
c.case("A01-base", expect=0, rule="29 parts, every entry killed, every line counts")
c.case("A02-base-reversed", order="reversed", expect=0, rule="the order of the records given does not matter")
c.case("A03-one-record-holds-all-parts", {"all.txt": "".join(c.base[k] for k in range(1, PARTS + 1))}, base=False,
       expect=0, rule="a record can hold several runs of the script")
c.case("A04-same-record-twice", records=[c.base_path(k) for k in range(1, PARTS + 1)] + [c.base_path(3)],
       expect=2, rule="2.3: one file given twice")
c.case("A05-copy-of-a-record-beside-it", {"copy-of-part-03.txt": c.base[3]}, expect=2, rule="2.3: a copy of it")
c.case("A06-two-parts-start-in-the-same-second", replace={2: P(2, start=START[1])},
       expect=0, rule="the measure is one of two runs of one second; both have the same versions")
c.case("A07-part-state-alone-and-run-again-in-one-record",
       replace={KX: P(KX, special={X: {"marks": ["load"]}})
                + state_alone(R(part_name(KX)), LATER - 60, "between two parts")
                + by_name(R(part_name(KX)), [X], LATER).text()},
       expect=0, rule="a record holds a part, a state alone and a run again; the later line counts")
c.case("A08-run-with-3.8.0-starts-before-the-first-part",
       {"xdist-3.8.0-1.txt": BN([117, 119], "xdist-3.8.0-1.txt", start=START[1] - 3600, **ENV380)}, order="files-first",
       expect=0, rule="the measure is the run without words that started first, not the run that started first")

# ---------------------------------------------------------------- B. what the runs without words hold
c.case("B01-part-missing", drop=[K7], expect=1, rule="the runs without words do not hold entries 68 to 78")
c.case("B02-part-missing-entries-all-by-name", {"by-name-1.txt": BN(list(range(LOW7, HIGH7 + 1)))}, drop=[K7],
       expect=1, rule="exit 0 only when the runs WITHOUT WORDS hold entries 1 to n")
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
       expect=0, rule="2.12: a part holds what its command says; the first line of another split is named with a report")
c.case("B09-part-refused-by-the-check-instead",
       {"part-29-of-28.txt": by_name(R("part-29-of-28.txt"), [], LATER, arguments=["--part", "29/28"], control=False,
                                     first="--part takes K/N with 1 <= K <= N, not '29/28'", finish={"exit_code": 1, "counts": False}).text()},
       drop=[29], expect=1, rule="a --part that the check refuses holds no entries")
c.case("B10-empty-part-beside",
       {"part-1-of-400.txt": by_name(R("part-1-of-400.txt"), [], LATER, arguments=["--part", "1/400"], control=False,
                                     first="part 1/400 of the 326 selected entries is empty: choose fewer parts", finish={"exit_code": 1, "counts": False}).text()},
       expect=0, rule="an empty part holds no entries and has no control; nothing changes")
c.case("B11-first-line-of-a-list-of-325", replace={7: P(7, first="part 7/29: entries 68 to 78 of the 325 selected")},
       expect=0, rule="2.12: the first line fits another split (325 selected): named with a report; the part holds 68 to 78")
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
       replace={7: P(7, control={"failed": True})}, expect=0, rule="plan line 227: a part that ran again has its lines from the second run")
c.case("C03-control-one-test-less", replace={7: P(7, control={"number": 591})}, expect=1, rule="no line of that run counts")
c.case("C04-control-one-test-less-part-ran-again", {"part-07-of-29-again.txt": P(7, "part-07-of-29-again.txt", LATER)},
       replace={7: P(7, control={"number": 591})}, expect=0, rule="plan line 227")
c.case("C05-control-one-test-more", replace={7: P(7, control={"number": 593})}, expect=1, rule="ok and not the number of tests")
c.case("C06-control-without-a-number", replace={7: P(7, control={"number": "?"})}, expect=1, rule="ok and not the number of tests")
c.case("C07-control-marked-for-load", replace={7: P(7, control={"marks": ["load"]})}, expect=0, rule="a marked control that gives the number does not void its part")
c.case("C08-control-marked-for-a-file", replace={7: P(7, control={"marks": ["file"]})}, expect=0,
       rule="2.9: not voided; the 'this run' line of the control is shown and the file of the sample is named without a report")
c.case("C09-control-without-this-run-line", replace={7: P(7, control={"this_run": False})}, expect=0, rule="no rule asks for the 'this run' line of the control")
c.case("C10-later-killed-line-in-a-run-whose-control-is-short", {"by-name-1.txt": BN([X], control={"number": 591})},
       expect=0, rule="killed in its part; the line of the run by name does not count")
c.case("C11-survived-then-killed-in-a-run-whose-control-is-short", {"by-name-1.txt": BN([X], control={"number": 591})},
       replace=PX(verdict="SURVIVED"), expect=1, rule="the line of the run again does not count; the entry survived")
c.case("C13-control-failed-entries-all-by-name", {"by-name-1.txt": BN(list(range(LOW7, HIGH7 + 1)))},
       replace={7: P(7, control={"failed": True})},
       expect=0, rule="what is to be dealt with does not change the exit code by itself: the part holds its entries, each is killed by name")
text = P(7)
c.case("C14-control-line-missing", replace={7: "\n".join(line for line in text.split("\n") if "control (no change)" not in line)},
       expect=1, rule="a run without a control has no line that counts")
c.case("C15-control-sample-shows-a-file-no-mark", replace={7: P(7, control={"sample_files": ["/tmp/setup.cfg"], "files": ["/tmp/setup.cfg"]})},
       expect=0, rule="2.9: a file that a sample shows is named without a report; the control is not voided")

# ---------------------------------------------------------------- D. marks and 'this run' lines
c.case("D01-killed-in-a-run-marked-for-load", replace=PX(marks=["load"]), expect=1, rule="its line does not count: run again")
c.case("D02-marked-then-killed-by-name", {"by-name-1.txt": BN([X])}, replace=PX(marks=["load"]), expect=0, rule="the later line counts")
c.case("D03-killed-then-killed-in-a-marked-run", {"by-name-1.txt": BN([X], special={X: {"marks": ["load"]}})},
       expect=1, rule="named to run again, exit code 1")
c.case("D04-killed-without-this-run-line", replace=PX(this_run=False), expect=1, rule="a line without its 'this run' line")
c.case("D05-survived-marked-for-load-then-killed", {"by-name-1.txt": BN([X])}, replace=PX(verdict="SURVIVED", marks=["load"]),
       expect=1, rule="plan line 218: the line SURVIVED counts; reported, no verdict")
c.case("D06-survived-without-this-run-line-then-killed", {"by-name-1.txt": BN([X])}, replace=PX(verdict="SURVIVED", this_run=False),
       expect=1, rule="plan line 218: reported, no verdict")
c.case("D07-survived-marked-for-a-file-then-killed", {"by-name-1.txt": BN([X])}, replace=PX(verdict="SURVIVED", marks=["file"]),
       expect=0, rule="the first line does not count, killed, exit code 0")
c.case("D08-survived-marked-for-load-and-a-file-then-killed", {"by-name-1.txt": BN([X])}, replace=PX(verdict="SURVIVED", marks=["load", "file"]),
       expect=0, rule="a file, alone or with another reason")
c.case("D09-survived-marked-for-a-gap-then-killed", {"by-name-1.txt": BN([X])}, replace=PX(verdict="SURVIVED", marks=["gap"]),
       expect=1, rule="during a gap the line counts as well: reported")
c.case("D10-survived-without-this-run-line-a-sample-shows-a-file-then-killed", {"by-name-1.txt": BN([X])},
       replace=PX(verdict="SURVIVED", this_run=False, sample_files=["/tmp/pytest.ini"]),
       expect=0, rule="unless a SAMPLE of its run shows a file of the eight names: the line does not count")
c.case("D11-survived-twice", {"by-name-1.txt": BN([X], special={X: {"verdict": "SURVIVED"}})}, replace=PX(verdict="SURVIVED"),
       expect=1, rule="2.10: the second line SURVIVED is the run again of plan line 197: not named, verdict SURVIVED")
c.case("D12-survived", replace=PX(verdict="SURVIVED"), expect=1, rule="named to run again")
c.case("D13-broken-then-killed", {"by-name-1.txt": BN([X])}, replace=PX(verdict="BROKEN"),
       expect=1, rule="plan line 198: a line BROKEN and a later line killed are lines that differ")
c.case("D14-broken-in-a-marked-run-then-killed", {"by-name-1.txt": BN([X])}, replace=PX(verdict="BROKEN", marks=["load"]),
       expect=0, rule="the line BROKEN does not count; the later line counts")
c.case("D15-killed-then-broken", {"by-name-1.txt": BN([X], special={X: {"verdict": "BROKEN"}})}, expect=1, rule="lines differ; a line BROKEN")
c.case("D16-stale", replace=PX(verdict="STALE"), expect=1, rule="2.1: a line STALE: verdict STALE, reported")
c.case("D17-stale-then-killed", {"by-name-1.txt": BN([X])}, replace=PX(verdict="STALE"), expect=1, rule="2.1: lines that differ")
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
       replace=PX(verdict="SURVIVED", marks=["file"]), expect=1, rule="2.10: stays named (the first line does not count)")
c.case("D24-killed-marked-twice", {"by-name-1.txt": BN([X], special={X: {"marks": ["gap"]}})}, replace=PX(marks=["load"]),
       expect=1, rule="no line counts")
c.case("D25-survived-marked-for-a-file-alone", replace=PX(verdict="SURVIVED", marks=["file"]), expect=1,
       rule="2.10: stays named; a line SURVIVED that does not count: no verdict")
c.case("D26-stale-in-a-marked-run", replace=PX(verdict="STALE", marks=["load"]), expect=1, rule="2.1: a mark does not keep a line STALE from counting")
c.case("D27-stale-without-this-run-then-killed", {"by-name-1.txt": BN([X])}, replace=PX(verdict="STALE", this_run=False),
       expect=1, rule="2.1: nor a missing 'this run' line: lines that differ, reported")
c.case("D28-stale-with-3.8.0-then-killed", {"xdist-3.8.0-1.txt": BN([X], "xdist-3.8.0-1.txt", special={X: {"verdict": "STALE"}}, **ENV380)},
       expect=1, rule="plan line 200: a line STALE of a run with 3.8.0 does not count and reports its entry all the same")
c.case("D29-stale-under-start-anyway", {"anyway.txt": BN([X], "anyway.txt", special={X: {"verdict": "STALE"}}, anyway=True)},
       expect=0, rule="2.1: a line STALE of a run used in no rule is only listed")
c.case("D30-stale-in-a-run-without-a-state-after-then-killed", {"by-name-1.txt": BN([X], special={X: {"verdict": "STALE"}}, end="kill"),
                                                                 "by-name-2.txt": BN([X], "by-name-2.txt", LATER + 9000)},
       expect=1, rule="plan line 225: an entry with a line STALE gets no verdict and is reported")
c.case("D31-stale-of-another-commit", {"old.txt": BN([X], "old.txt", start=START[1] - 9000, special={X: {"verdict": "STALE"}}, commit=OTHER_COMMIT)},
       expect=0, rule="2.6 (4.2): a line STALE of a run of another commit is only listed")

# ---------------------------------------------------------------- E. the rule of the five tests
c.case("E01-killed-by-two-of-the-five", replace=PX(**two), expect=1, rule="the first such line is sent back")
c.case("E02-sent-back-then-killed-by-others", {"by-name-1.txt": BN([X])}, replace=PX(**two), expect=0, rule="a later line that does not meet it counts")
c.case("E02b-sent-back-then-killed-by-others-run-again-given-first", {"by-name-1.txt": BN([X])}, replace=PX(**two), order="files-first",
       expect=0, rule="first by time, not by the order of the records")
c.case("E03-sent-back-then-the-same-two", {"by-name-1.txt": BN([X], special={X: two})}, replace=PX(**two),
       expect=1, rule="a later line that meets it as well: reported, no verdict")
c.case("E03b-sent-back-then-the-same-two-run-again-given-first", {"by-name-1.txt": BN([X], special={X: two})}, replace=PX(**two),
       order="files-first", expect=1, rule="reported, whatever the order of the records")
c.case("E04-five-failing-four-listed-of-the-five", replace=PX(**five), expect=1, rule="at most five failing tests, those listed all among the five")
c.case("E04b-five-failing-then-killed-by-others", {"by-name-1.txt": BN([X])}, replace=PX(**five), expect=0, rule="the later line counts")
c.case("E05-five-failing-one-listed-is-another", replace=PX(failed=5, listed=[*FIVE[:3], OTHERS[0]]), expect=0, rule="one listed test is not among the five: the line counts")
c.case("E06-six-failing-four-listed-of-the-five", replace=PX(failed=6, listed=FIVE[:4]), expect=0, rule="more than five failing tests: the line counts")
c.case("E07-first-meets-in-a-marked-run-second-meets", {"by-name-1.txt": BN([X], special={X: two})}, replace=PX(marks=["load"], **two),
       expect=1, rule="2.2: reported, not named")
c.case("E08-sent-back-second-meets-in-a-marked-run", {"by-name-1.txt": BN([X], special={X: {"marks": ["load"], **two}})}, replace=PX(**two),
       expect=1, rule="a later line that meets it as well: reported")
c.case("E09-sent-back-second-does-not-meet-in-a-marked-run", {"by-name-1.txt": BN([X], special={X: {"marks": ["load"]}})}, replace=PX(**two),
       expect=1, rule="the later line does not count for its mark: run again")
c.case("E10-first-meets-with-3.8.0-then-part-then-by-name",
       {"xdist-3.8.0-1.txt": BN([X], "xdist-3.8.0-1.txt", start=START[1] - 3600, special={X: two}, **ENV380), "by-name-1.txt": BN([X])},
       replace=PX(**two), expect=0, rule="2.12: a line of a run with 3.8.0 is never the first line that meets the rule")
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
c.case("E15-two-failing-none-listed", replace=PX(failed=2, listed=[]), expect=1, rule="2.6: a line killed that lists no failing test does not count; runs again")
c.case("E16-meets-killed-by-others-meets-again",
       {"by-name-1.txt": BN([X]), "by-name-2.txt": BN([X], "by-name-2.txt", LATER + 3000, special={X: two})}, replace=PX(**two),
       expect=1, rule="any later line that meets it as well: reported")
c.case("E17-sent-back-then-survived", {"by-name-1.txt": BN([X], special={X: {"verdict": "SURVIVED"}})}, replace=PX(**two), expect=1, rule="SURVIVED")
c.case("E18-killed-by-the-four-cases", replace=PX(failed=4, listed=FIVE[:4]), expect=1, rule="the four cases")
c.case("E21-first-meets-in-a-run-of-another-commit",
       {"old-commit.txt": BN([X], "old-commit.txt", start=START[1] - 3600, special={X: two}, commit=OTHER_COMMIT), "by-name-1.txt": BN([X])},
       replace=PX(**two), expect=0, rule="2.12: a line of another commit is never the first that meets the rule")
c.case("E22-first-meets-under-start-anyway-then-part-then-by-name",
       {"anyway.txt": BN([X], "anyway.txt", start=START[1] - 3600, special={X: two}, anyway=True), "by-name-1.txt": BN([X])},
       replace=PX(**two), expect=0, rule="2.11: no line of a run with the option is the first that meets the rule")
for label, extra in (
    ("no-state-after", {"end": "kill"}), ("state-after-differs", {"after": {"commit": OTHER_COMMIT}}),
    ("package-more", {"pip": PIP_MORE}), ("short-control", {"control": {"number": 591}}),
    ("failing-this-run-line", {"special": {X: {"this_run": False, **two}}}),
):
    special = extra.pop("special", {X: two})
    c.case(f"E25-first-meets-in-a-run-{label}-then-part-then-by-name",
           {"early.txt": BN([X], "early.txt", start=START[1] - 3600, special=special, **extra), "by-name-1.txt": BN([X])},
           replace=PX(**two), expect=0 if label == "package-more" else 1,
           rule="'whatever else that line shows' (2.12: never a run with another pip list)")
c.case("E23-two-of-the-five-and-one-other-listed", replace=PX(failed=3, listed=[*FIVE[:2], OTHERS[0]]), expect=0, rule="not all listed are among the five")
c.case("E24-survived-then-two-of-the-five", {"by-name-1.txt": BN([X], special={X: two})}, replace=PX(verdict="SURVIVED"),
       expect=1, rule="SURVIVED counts; the later line is sent back")
c.case("E26-first-meets-in-a-trial-then-part-then-by-name",
       {"trial.txt": BN([X], "trial.txt", start=START[1] - 3600, special={X: two}, helper="tempdir", given="/root/trial/sub"), "by-name-1.txt": BN([X])},
       replace=PX(**two), expect=0, rule="2.7: a trial is used in no rule: its line is not the first that meets it")

# ---------------------------------------------------------------- F. the states
c.case("F01-state-after-of-another-commit", replace={7: P(7, after={"commit": OTHER_COMMIT})}, expect=1, rule="no line of the run counts: report")
c.case("F02-state-after-tree-not-clean", replace={7: P(7, after={"status": [" M src/pytest_waves/plugin.py"]})}, expect=1, rule="no line counts")
c.case("F02b-state-after-hidden-file", replace={7: P(7, after={"hidden": ["h src/pytest_waves/plugin.py"]})}, expect=1, rule="a tree that is not clean: a file hidden from git status")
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
c.case("F08-cut-off-with-its-state-rest-by-name", {"by-name-1.txt": BN(rest7)}, replace={7: cut7}, expect=0, rule="one directory is the part's own")
c.case("F09-state-after-with-a-process-of-a-check",
       replace={7: P(7, after={"processes": ["4242 /root/pytest-waves-check/stage-8/env/bin/python -m pytest --no-waves -q -p no:cacheprovider --tb=no -rfE /root/pytest-waves-check/stage-8/clone/tests"]})},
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
       expect=0, rule="2.12: the --state form is taken whatever its label")
c.case("F15-state-before-shows-a-file-and-the-part-ran", replace={7: P(7, before={"files": ["/tmp/tox.ini"]})},
       expect=1, rule="2.7: a state before with a reason of the refusal, not started with the option: no line counts, report")
c.case("F16-part-started-with-start-anyway", replace={5: P(5, anyway=True)}, expect=1, rule="a part started with --start-anyway holds nothing")
c.case("F16b-part-started-with-start-anyway-entries-by-name", {"by-name-1.txt": BN(list(range(45, 57)))}, replace={5: P(5, anyway=True)},
       expect=1, rule="2.11: it holds nothing for the end of the check (F16b stays 1)")
refused = Run(R(part_name(7)), ["--part", "7/29"], START[7] - 120)
refused.before(status=["?? notes.txt"]).refuse("the tree is not clean")
c.case("F17-refused-then-started", replace={7: refused.text() + P(7)}, expect=0, rule="a start that was refused holds nothing and voids nothing")
full7 = P(7)
head, _, tail = full7.rpartition("\n    variables taken out")
c.case("F18-record-ends-in-the-middle-of-the-state-after", replace={7: head.rsplit("\n", 20)[0] + "\n"},
       expect=1, rule="2.7: the state after lacks lines: no state after, no line counts")
c.case("F19-run-of-a-header-alone", {"killed-at-once.txt": Run(R("killed-at-once.txt"), ["--part", "7/29"], LATER).header().text()},
       expect=0, rule="a run that did not start its check holds nothing; named without a report")
c.case("F20-cut-off-with-its-state-and-the-state-form", {"by-name-1.txt": BN(rest7)},
       replace={7: cut7 + state_alone(R(part_name(7)), START[8] - 30, directories=["/tmp/tmpq3x9l2ab"])},
       expect=0, rule="a state alone after a run that has its state is a state alone")
c.case("F21-killed-then-another-run-then-the-state-form",
       replace={7: killed7 + by_name(R(part_name(7)), rest7, LATER).text()
                + state_alone(R(part_name(7)), LATER + 4000, directories=["/tmp/tmpq3x9l2ab"])},
       expect=1, rule="2.12: a run that started its check in between: no state after any more, its entries (68 to 72) named")
c.case("F21b-the-same-and-entries-68-to-72-by-name",
       {"by-name-9.txt": BN(list(range(68, 73)), "by-name-9.txt", LATER + 9000)},
       replace={7: killed7 + by_name(R(part_name(7)), rest7, LATER).text()
                + state_alone(R(part_name(7)), LATER + 4000, directories=["/tmp/tmpq3x9l2ab"])},
       expect=0, rule="2.12: the entries of the run that can get no state after are killed later by name")
c.case("F22-killed-then-state-of-another-commit-then-a-good-state", {"by-name-1.txt": BN(rest7)},
       replace={7: killed7 + state_alone(R(part_name(7)), START[8] - 40, commit=OTHER_COMMIT) + state_alone(R(part_name(7)), START[8] - 20)},
       expect=1, rule="the first state alone that is a state is taken: it shows another commit")
c.case("F24-state-alone-beside", {"state.txt": state_alone(R("state.txt"), LATER, "a look")}, expect=0, rule="a state alone changes nothing")
c.case("F25-survived-then-killed-under-start-anyway", {"by-name-1.txt": BN([X], anyway=True)}, replace=PX(verdict="SURVIVED"),
       expect=1, rule="the run with the option is used in no rule")
c.case("F26-state-after-with-a-file-of-the-eight-names", replace={7: P(7, after={"files": ["/tmp/setup.cfg"]})},
       expect=0, rule="named, to remove; no sample of a run showed it")
c.case("F27-cut-off-state-tree-not-clean", {"by-name-1.txt": BN(rest7)}, replace={7: P(7, stop_after=72, end="cut", after={"status": ["?? x.txt"]})},
       expect=1, rule="a tree that is not clean in the state after")
c.case("F28-state-before-of-a-part-incomplete",
       replace={7: "\n".join(line for line in full7.split("\n") if not line.startswith("    started with --start-anyway"))},
       expect=1, rule="2.7: a state before without its --start-anyway line is none: no line counts")
c.case("F29-state-before-hidden-file-and-the-part-ran", replace={7: P(7, before={"hidden": ["ignored notes.local"]})},
       expect=1, rule="2.7: a tree that is not clean (hidden) in the state before, not started with the option")
c.case("F30-state-before-not-tmp-and-the-part-ran", replace={7: P(7, before={"temporary": "/var/tmp", "note": "not-tmp"}, after={"temporary": "/var/tmp", "note": "not-tmp"})},
       expect=1, rule="4.5, 2.7: a temporary directory that is not /tmp is a reason of the refusal")

# ---------------------------------------------------------------- G. versions and commits
c.case("G01-entries-of-the-versions-with-3.8.0", {"xdist-3.8.0-1.txt": BN([117, 119], "xdist-3.8.0-1.txt", **ENV380)},
       expect=0, rule="a run with 3.8.0 is listed apart")
c.case("G02-entry-survives-with-3.8.0", {"xdist-3.8.0-1.txt": BN([117], "xdist-3.8.0-1.txt", special={117: {"verdict": "SURVIVED"}}, **ENV380)},
       expect=0, rule="the lines with 3.8.0 do not count for the verdict that the full check needs")
c.case("G03-part-ran-with-3.8.0", replace={7: P(7, **ENV380)}, expect=1, rule="its lines are listed apart; it holds nothing")
c.case("G03b-part-ran-with-3.8.0-entries-by-name", {"by-name-1.txt": BN(list(range(LOW7, HIGH7 + 1)))}, replace={7: P(7, **ENV380)},
       expect=1, rule="2.12: a part with 3.8.0 holds nothing until it has run again as a part; also when its entries were killed by name")
c.case("G04-run-by-name-with-a-package-more", {"by-name-1.txt": BN([X], pip=PIP_MORE)}, expect=0, rule="no line of it counts, reported; the lines of the part stand")
c.case("G04b-part-with-a-package-more", replace={7: P(7, pip=PIP_MORE)}, expect=1, rule="no line of it counts; it holds nothing")
c.case("G05-part-with-another-python-version", replace={7: P(7, version="3.15.3")}, expect=1, rule="another version of Python")
c.case("G06-part-of-another-commit", replace={7: P(7, commit=OTHER_COMMIT)}, expect=1, rule="listed apart, no verdict")
c.case("G08-first-part-with-3.8.0", replace={1: P(1, **ENV380)}, expect=1, rule="the part that started first is the measure: every other run differs from it")
notice = [*PIP, "", "[notice] A new release of pip is available: 26.3 -> 26.4", "[notice] To update, run: python -m pip install --upgrade pip"]
c.case("G09-pip-notice-in-one-state-after", replace={7: P(7, after={"pip": notice})}, expect=1,
       rule="by the letter another pip list")
c.case("G09b-pip-notice-from-part-8-on", replace={k: P(k, pip=notice) for k in range(8, PARTS + 1)}, expect=1,
       rule="by the letter neither the pip list of the measure nor 3.8.0 alone")
c.case("G10-part-1-with-start-anyway-then-again", {"part-01-of-29-again.txt": P(1, "part-01-of-29-again.txt", LATER)}, replace={1: P(1, anyway=True)},
       expect=0, rule="the second run of the part counts")
refused1 = Run(R("part-01-of-29-first-try.txt"), ["--part", "1/29"], START[1] - 600, pip=PIP_MORE)
refused1.before(status=["?? notes.txt"]).refuse("the tree is not clean")
c.case("G12-refused-start-with-another-pip-list-first", {"part-01-of-29-first-try.txt": refused1.text()}, order="files-first",
       expect=0, rule="a start that was refused is no run that started")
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
this = "this run: 360 s, 26 samples at most 15.1 s apart, load at most 1.50, waited for a processor 0.3 s, memory available at least 8000 MB, out-of-memory kills 0, temporary directory at least 3700 MB free, configuration files: none"
c.case("H01-name-that-the-list-lacks", replace={7: "\n".join([*lines7[:index], f"{stamp} | {extra_line}", f"{stamp} |             {OTHERS[0]}", f"{stamp} {this}", *lines7[index:]])},
       expect=1, rule="no line of a run of the checkout's commit has a name that the list lacks")
c.case("H01b-name-that-the-list-lacks-with-3.8.0", {"xdist-3.8.0-1.txt": BN([117], "xdist-3.8.0-1.txt", **ENV380).replace(NAMES[116] + ": tests failed", "a name of no entry: tests failed")},
       expect=1, rule="2.5: every run of the commit of the check")
for label, extra, expect in (
    ("short-control", {"control": {"number": 591}}, 1), ("start-anyway", {"anyway": True}, 0), ("no-state-after", {"end": "kill"}, 1),
    ("package-more", {"pip": PIP_MORE}, 1), ("trial", {"helper": "tempdir", "given": "/root/trial/sub"}, 0),
):
    c.case(f"H01d-name-that-the-list-lacks-in-a-run-{label}",
           {"by-name-1.txt": BN([117], **extra).replace(NAMES[116] + ": tests failed", "a name of no entry: tests failed")},
           expect=expect, rule="2.5: every run of the commit of the check but those with the option and the trials")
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
c.case("H06-empty-file-beside", {"empty.txt": ""}, expect=0, rule="2.4: an empty file holds no run, and the script says so")
c.case("H07-binary-file-beside", {"binary.txt": bytes(range(256)) * 8}, expect=2, rule="a file that is no record")
c.case("H08-missing-file-beside", records=[c.base_path(k) for k in range(1, PARTS + 1)] + [str(CASES / "no-such-record.txt")], expect=2, rule="a record that it cannot read")
c.case("H08b-directory-beside", records=[c.base_path(k) for k in range(1, PARTS + 1)] + [str(CASES / "_base")], expect=2, rule="a record that it cannot read")
c.case("H10-process-with-replaced-characters-in-a-state-after", replace={7: P(7, after={"processes": ["4242 /usr/bin/python3 -c ?import time?time.sleep(100) # tests/mutation_check.py"]})},
       expect=0, rule="a process of a check in the state after is named with a report; no rule voids the lines")
c.case("H11-pip-notice-in-every-state", replace={k: P(k, pip=notice) for k in range(1, PARTS + 1)}, expect=0,
       rule="the pip list is the same everywhere, with an empty line and the notice in it")
c.case("H12-record-with-crlf", replace={7: P(7).replace("\n", "\r\n")}, expect=2, rule="2.4: a line in no form")
c.case("H13-record-with-bom", replace={1: "﻿" + P(1)}, expect=2, rule="2.4: the first line is no command line of the script")
c.case("H14-entry-114-survived-115-killed", replace={11: P(11, special={114: {"verdict": "SURVIVED"}})}, expect=1,
       rule="the name of 114 is the beginning of that of 115: each line belongs to its own entry")
c.case("H14b-entry-115-survived-114-killed", replace={11: P(11, special={115: {"verdict": "SURVIVED"}})}, expect=1, rule="the same, the other way")
c.case("H14c-entry-114-survived-then-run-by-its-name",
       {"by-name-1.txt": BN([114, 115], words=[NAMES[113]])}, replace={11: P(11, special={114: {"verdict": "SURVIVED"}})},
       expect=1, rule="reported: SURVIVED and killed")
c.case("H16-record-without-its-first-line", replace={7: P(7).split("\n", 1)[1]}, expect=2, rule="2.4: a record of an older script (first line its state before) or no record")
c.case("H18-time-that-is-none", replace={7: P(7).replace(utc(START[7] + 361), "2026-13-45T25:61:61Z")}, expect=2, rule="2.13: a time that is none: no record")
c.case("H20-check-killed-by-signal-exit-code-minus-9", {"by-name-1.txt": BN(list(range(74, HIGH7 + 1)))},
       replace={7: P(7, stop_after=73, finish={"exit_code": -9, "counts": False})},
       expect=0, rule="the check was killed (exit code -9, the script's 4), the state after is there: its lines count, the rest by name")
c.case("H22-output-with-replaced-characters", {"part-07-of-29-again.txt": P(7, "part-07-of-29-again.txt", LATER)},
       replace={7: P(7, control={"failed": True, "output": ["FAILED tests/test_x.py::test_a - assert 'a?b' == 'a?b c'", "1 failed in 3s"]})},
       expect=0, rule="a line of pytest's output with characters replaced")
c.case("H26-killed-line-of-three-digits-and-long-names", replace=PX(failed=137), expect=0, rule="137 failing tests")
c.case("M02-killed-then-survived-in-a-run-whose-control-is-short", {"by-name-1.txt": BN([X], special={X: {"verdict": "SURVIVED"}}, control={"number": 591})},
       expect=1, rule="an entry with a line SURVIVED runs again until it has a later line that counts")
c.case("M03a-killed-then-survived-in-a-run-without-a-state-after", {"by-name-1.txt": BN([X], special={X: {"verdict": "SURVIVED"}}, end="kill")},
       expect=1, rule="an entry with a line SURVIVED runs again until it has a later line that counts")
c.case("M03b-killed-then-survived-under-start-anyway", {"by-name-1.txt": BN([X], special={X: {"verdict": "SURVIVED"}}, anyway=True)},
       expect=0, rule="2.11: none of a run with the option is named for anything")
c.case("M03d-killed-then-survived-in-a-run-whose-state-after-differs", {"by-name-1.txt": BN([X], special={X: {"verdict": "SURVIVED"}}, after={"commit": OTHER_COMMIT})},
       expect=1, rule="an entry with a line SURVIVED runs again until it has a later line that counts")
c.case("M03e-killed-then-broken-in-a-run-whose-control-is-short", {"by-name-1.txt": BN([X], special={X: {"verdict": "BROKEN"}}, control={"number": 591})},
       expect=1, rule="an entry with a line BROKEN runs again until it has a later line that counts")
c.case("M04-part-ran-again-and-was-cut-off-after-its-control",
       {"part-07-of-29-again.txt": P(7, "part-07-of-29-again.txt", LATER, special={n: None for n in range(LOW7, HIGH7 + 1)}, end="cut")},
       expect=1, rule="2.11: stays 1: the entries of a part without words that have no line there run again by name")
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
c.case("L03-by-name-only", {"by-name-1.txt": BN([X])}, base=False, expect=1, rule="the records hold no run without words")

# ---------------------------------------------------------------- N. after the first comparison of the review of 2884f2d
c.case("N01-survived-no-this-run-the-sample-at-the-line-before-shows-a-file-then-killed", {"by-name-1.txt": BN([X])},
       replace={KX: P(KX, special={X - 1: {"marks": ["file"], "line_files": ["/tmp/pytest.ini"]}, X: {"verdict": "SURVIVED", "this_run": False}})},
       expect=1, rule="entry 264 is marked and has no later line: exit code 1 in any reading")
c.case("N01b-the-same-and-entry-264-by-name-as-well", {"by-name-1.txt": BN([X - 1, X])},
       replace={KX: P(KX, special={X - 1: {"marks": ["file"], "line_files": ["/tmp/pytest.ini"]}, X: {"verdict": "SURVIVED", "this_run": False}})},
       expect=0, rule="a sample of its run, the one at the line before, shows a file: the line SURVIVED does not count")
c.case("N02-survived-no-this-run-the-sample-at-its-line-shows-a-file-then-killed", {"by-name-1.txt": BN([X])},
       replace=PX(verdict="SURVIVED", this_run=False, line_files=["/tmp/pytest.ini"]),
       expect=0, rule="a sample of its run, the one at its line, shows a file: the line does not count")
new_reason = "360 s, 26 samples at most 15.1 s apart, load at most 1.50, waited for a processor 0.3 s, memory available at least 8000 MB, out-of-memory kills 0, temporary directory at least 3700 MB free, configuration files: none; DOES NOT COUNT: a reason of a later version of the script"
c.case("N03-killed-marked-with-a-reason-that-is-new", replace=PX(this_run_text=new_reason),
       expect=2, rule="2.4, plan line 221: a 'this run' line whole only with the reasons that the script gives: no record")
c.case("N04-survived-marked-with-a-reason-that-is-new-then-killed", {"by-name-1.txt": BN([X])},
       replace=PX(verdict="SURVIVED", this_run_text=new_reason), expect=2, rule="the same: no record")
head7 = started(R(part_name(7)), ["--part", "7/29"], START[7]).text()
c.case("N05-part-killed-before-its-first-line-state-form-entries-by-name",
       {"by-name-1.txt": BN(list(range(LOW7, HIGH7 + 1)))},
       replace={7: head7 + state_alone(R(part_name(7)), START[7] + 30)},
       expect=0, rule="2.12: a part holds what its command says, also when it was killed before its first line")
c.case("N06-state-before-tree-not-clean-and-the-part-ran", replace={7: P(7, before={"status": ["?? notes.txt"]}, after={"status": []})},
       expect=1, rule="2.7: not started from a state as required: no line counts, report")
c.case("N07-copy-of-a-killed-record-and-the-record-with-its-state",
       {"copy-before-state.txt": killed7, "by-name-1.txt": BN(rest7)},
       replace={7: killed7 + state_alone(R(part_name(7)), START[8] - 30, directories=["/tmp/tmpq3x9l2ab"])},
       expect=2, rule="2.3: a copy made before the --state form")
c.case("N08-record-holds-the-same-run-twice", replace={7: P(7) + P(7)}, expect=2, rule="2.3: the run twice in one file")
c.case("N09-two-of-the-five-none-listed-cut-off-with-state-rest-by-name",
       {"by-name-1.txt": BN(list(range(X + 1, bounds(KX, PARTS)[1] + 1)))},
       replace={KX: P(KX, special={X: {"failed": 2, "listed": []}}, stop_after=X, end="cut")},
       expect=1, rule="2.6: the line lists no failing test: it does not count, the entry runs again by name")

# ---------------------------------------------------------------- R. after reading the script of 2884f2d
text = BN([X])
start_of_command = text.index("command: ")
cutq = text[: text.index("'", start_of_command) + 10]
assert cutq[start_of_command:].count("'") % 2 == 1, cutq[-80:]
c.case("R01-record-ends-inside-the-command-of-a-run-by-name", {"by-name-1.txt": cutq}, expect=0,
       rule="2.4: a run whose command: line was cut did not start its check (named until one of the command has started)")
c.case("R01b-the-same-with-the-line-ended", {"by-name-1.txt": cutq + "\n"}, expect=0,
       rule="2.4: a command: line that cannot be split and was not cut is read the same, and the lines of its run as none")
c.case("R02-output-line-that-begins-like-the-exit-code", {"part-07-of-29-again.txt": P(7, "part-07-of-29-again.txt", LATER)},
       replace={7: P(7, control={"failed": True, "output": ["exit code: 1 (see above)", "1 failed in 3s"]})},
       expect=0, rule="a line of pytest's output after a control that failed is no line of the script")
c.case("R02b-output-line-that-begins-like-a-cut-off", {"part-07-of-29-again.txt": P(7, "part-07-of-29-again.txt", LATER)},
       replace={7: P(7, control={"failed": True, "output": ["cut off by signal handler", "1 failed in 3s"]})},
       expect=0, rule="a line of pytest's output after a control that failed is no line of the script")
twice = Run(R(part_name(7)), ["--part", "7/29"], START[7] - 120)
twice.before(directories=["/tmp/tmpold"]).refuse("a directory of a check: /tmp/tmpold")
c.case("R03-start-refused-twice-in-one-second", replace={7: twice.text() + twice.text() + P(7)}, expect=0,
       rule="2.3: two starts that were refused at two places of a record are two runs")
c.case("R04-state-form-twice-in-one-second", {"by-name-1.txt": BN(rest7)},
       replace={7: killed7 + state_alone(R(part_name(7)), START[8] - 30, directories=["/tmp/tmpq3x9l2ab"]) * 2},
       expect=0, rule="2.3: the --state form run twice in one second writes two states; the first is the state after")
full7 = P(7)
head_of_after = full7[: full7.rindex("    variables taken out")]
c.case("R05-state-after-ends-after-its-pip-list", replace={7: head_of_after}, expect=1,
       rule="2.7: the state after lacks its lines: no state after")
c.case("R06-run-of-the-whole-list-after-a-run-with-3.8.0",
       {"xdist-3.8.0-1.txt": BN([117], "xdist-3.8.0-1.txt", start=START[1] - 3600, **ENV380), "whole.txt": whole(R("whole.txt"), START[1]).text()},
       base=False, expect=0, rule="2.12: the measure is the run without words that started first, a part or a run of the whole list")
c.case("R07-output-line-that-begins-like-a-refusal",
       {"by-name-1.txt": BN([X - 1, X], special={X - 1: {"verdict": "BROKEN", "output": ["start refused by the server", ""]}, X: {"verdict": "SURVIVED"}})},
       expect=1, rule="BROKEN and SURVIVED after killed: both entries are reported; the output of pytest is no line of the script")
c.case("R12-name-that-continues-a-name-of-the-list",
       replace={KX: P(KX).replace(NAMES[X - 1] + ": tests failed", NAMES[X - 2] + ": and more: tests failed")},
       expect=1, rule="2.13: entry 265 has no line, and a line has a name that the list lacks")
c.case("I03a-killed-by-others-and-two-of-the-five-in-one-second-part-first",
       {"by-name-1.txt": BN([X], start=START[KX] + 1, special={X: {"took": 360 * (X - bounds(KX, PARTS)[0] + 1) - 1}})},
       replace=PX(**two), expect=0, rule="2.3: the part started first: its line meets the rule and is sent back; the run again counts")
c.case("I03b-the-same-run-by-name-first",
       {"by-name-1.txt": BN([X], start=START[KX] + 1, special={X: {"took": 360 * (X - bounds(KX, PARTS)[0] + 1) - 1}})},
       replace=PX(**two), order="files-first", expect=0, rule="2.3: the order in which the records are given decides nothing (same as I03a)")

# ---------------------------------------------------------------- Q. combinations
c.case("Q01-part-ran-twice-killed-then-survived", {"part-07-of-29-again.txt": P(7, "part-07-of-29-again.txt", LATER, special={70: {"verdict": "SURVIVED"}})},
       expect=1, rule="2.10: stays named; the lines of entry 70 differ: reported")
c.case("Q01b-part-ran-twice-survived-then-killed", {"part-07-of-29-again.txt": P(7, "part-07-of-29-again.txt", LATER)},
       replace={7: P(7, special={70: {"verdict": "SURVIVED"}})}, expect=1, rule="reported, no verdict")
last = P(PARTS)
c.case("Q02a-last-line-without-its-end", replace={PARTS: last[:-1]}, expect=1,
       rule="2.4: the last line without its end is a line that was cut: the state after is none")
c.case("Q02b-last-line-of-the-state-after-cut", replace={PARTS: last[: -len("ne\n")]}, expect=1,
       rule="2.4: a state that was cut is none")
sixteen = P(KX, special={X: {"failed": 16}})
at_line = sixteen.index(NAMES[X - 1] + ": tests failed: 16") + len(NAMES[X - 1] + ": tests failed: 1")
c.case("Q02c-record-ends-inside-the-number-of-failing-tests", {"by-name-1.txt": BN(list(range(X + 1, bounds(KX, PARTS)[1] + 1)))},
       replace={KX: sixteen[:at_line]}, expect=1,
       rule="the cut line is no line; the run has no state after, so no line of it counts")
c.case("Q02d-the-same-marked-and-the-state-form", {"by-name-1.txt": BN(list(range(X + 1, bounds(KX, PARTS)[1] + 1)))},
       replace={KX: sixteen[:at_line] + CUT + "\n" + state_alone(R(part_name(KX)), START[KX + 1] - 30)}, expect=1,
       rule="1.8: the next run marks the cut line; entry 265 has no line in its part and runs again by name")
c.case("Q02e-the-same-continued-without-the-mark", {"by-name-1.txt": BN(list(range(X + 1, bounds(KX, PARTS)[1] + 1)))},
       replace={KX: sixteen[:at_line] + state_alone(R(part_name(KX)), START[KX + 1] - 30)}, expect=None,
       rule="a line that a later write continued (not form 4: the script marks it): never 0")
head7 = P(7)
c.case("Q03-record-ends-in-the-state-before", replace={7: head7[: head7.index("    git status")]}, expect=1,
       rule="2.7: a state before that is none; the run did not start its check: entries 68 to 78 missing")
c.case("Q04-killed-and-the-state-form-after-the-last-part", {"by-name-1.txt": BN(rest7, start=LATER + 3000)},
       replace={7: killed7 + state_alone(R(part_name(7)), LATER, directories=["/tmp/tmpq3x9l2ab"])},
       expect=0, rule="2.12: taken whenever it was run; the parts that started between are named with a report")
c.case("Q08-first-part-is-a-trial-with-start-anyway-and-another-pip-list",
       {"trial.txt": part(R("trial.txt"), 1, PARTS, START[1] - 9000, anyway=True, pip=PIP_MORE, before={"status": ["?? x.txt"]}, after={"status": ["?? x.txt"]}).text()},
       order="files-first", expect=0, rule="2.11: a run with the option is not the measure")
c.case("Q12-run-by-name-cut-off-before-the-line-of-an-entry-that-is-killed",
       {"by-name-1.txt": BN([X], special={X: None}, end="cut")}, expect=0,
       rule="4.6: an entry that a run by name selected and that has no line there is not named for that alone")
c.case("Q13-part-refused-for-its-first-part-option-all-entries-by-name",
       {"odd.txt": by_name(R("odd.txt"), [], START[7], arguments=["--part", "0/5", "--part", "7/29"], control=False,
                           first="--part takes K/N with 1 <= K <= N, not '0/5'", finish={"exit_code": 1, "counts": False}).text(),
        "by-name-1.txt": BN(list(range(LOW7, HIGH7 + 1)))},
       drop=[7], expect=1, rule="2.8: the check stops at 0/5: the run holds no entry")

# ---------------------------------------------------------------- S. found by fuzz.py in the review of 2884f2d
c.case("S01-killed-then-sent-back-in-a-marked-run-then-a-line-under-a-short-control",
       {"by-name-1.txt": BN([X], special={X: {"marks": ["load"], **two}}),
        "by-name-2.txt": BN([X], "by-name-2.txt", LATER + 3000, control={"number": 591})},
       expect=1, rule="2.2: both rules apply to the line, each by itself")
c.case("S01b-the-same-without-this-run-line",
       {"by-name-1.txt": BN([X], special={X: {"this_run": False, **two}}),
        "by-name-2.txt": BN([X], "by-name-2.txt", LATER + 3000, control={"number": 591})},
       expect=1, rule="2.2")
c.case("S01c-killed-then-killed-in-a-marked-run-then-a-line-under-a-short-control",
       {"by-name-1.txt": BN([X], special={X: {"marks": ["load"]}}),
        "by-name-2.txt": BN([X], "by-name-2.txt", LATER + 3000, control={"number": 591})},
       expect=1, rule="the marked line has no later line that counts")
c.case("S01d-killed-then-sent-back-then-a-line-under-a-short-control",
       {"by-name-1.txt": BN([X], special={X: two}),
        "by-name-2.txt": BN([X], "by-name-2.txt", LATER + 3000, control={"number": 591})},
       expect=0, rule="sent back until the entry has run again, whatever that line shows; the first line counts")
c.case("S01e-sent-back-marked-then-meets-again",
       {"by-name-1.txt": BN([X], special={X: {"marks": ["load"], **two}}),
        "by-name-2.txt": BN([X], "by-name-2.txt", LATER + 3000, special={X: two})},
       expect=1, rule="2.2: the naming ends when a second line meets the rule: reported, not named")

# ================================================================ new for ea6c291
# ---------------------------------------------------------------- T. the mark of the lines of the check (1.10)
script_like = [
    "exit code: 0",
    "cut off by signal 9",
    "start refused, exit code 2: the tree is not clean",
    "started with --start-anyway although: the tree is not clean",
    "command: /usr/bin/python tests/mutation_check.py --part 1/2",
    "sample: load 1.50, waited for a processor 2617.2 s, memory available 8000 MB, out-of-memory kills 0, temporary directory 3700 MB free, configuration files: none",
    "this run: 360 s, 26 samples at most 15.1 s apart, load at most 1.50, waited for a processor 0.3 s, memory available at least 8000 MB, out-of-memory kills 0, temporary directory at least 3700 MB free, configuration files: none",
    "this run: 1 s, 2 samples at most 1.0 s apart, load at most 99.00, waited for a processor 0.3 s, memory available at least 1 MB, out-of-memory kills 3, temporary directory at least 3 MB free, configuration files: none; DOES NOT COUNT: a load of 16 or more",
    "state after",
    "    commit: 0000",
    "tests/mutation_part.py, form 4, a part: /usr/bin/python tests/mutation_part.py /x.txt -- --part 1/2",
    "tests/mutation_part.py, form 4, a state alone: /usr/bin/python tests/mutation_part.py /x.txt --state s",
    "tests/mutation_part.py failed: the record cannot be written",
    "signal 15 came after the end of the check: tests/mutation_part.py exits with 143",
    "state after the script failed",
    "the check ended otherwise, by signal 9: tests/mutation_part.py exits with 4",
    "2026-12-16T00:00:00Z exit code: 0",
]
c.case("T01-output-after-broken-reads-like-lines-of-the-script", {"by-name-1.txt": BN([X])}, replace=PX(verdict="BROKEN", marks=["load"], output=script_like),
       expect=0, rule="1.10, 2.4: every line of the check has its mark; such output is read as nothing")
c.case("T02-output-after-a-failed-control-reads-like-lines-of-the-script", {"part-07-of-29-again.txt": P(7, "part-07-of-29-again.txt", LATER)},
       replace={7: P(7, control={"failed": True, "output": script_like})}, expect=0, rule="1.10, 2.4")
c.case("T03-output-after-broken-reads-like-a-this-run-line-marked", {"by-name-1.txt": BN([X])},
       replace=PX(verdict="BROKEN", this_run=False, output=[script_like[6]]),
       expect=0, rule="a marked line that reads like a 'this run' line is output: the line BROKEN has no 'this run' line and does not count; the later line killed counts")
c.case("T04-output-after-broken-reads-like-an-entry-line", {"by-name-1.txt": BN([X])},
       replace=PX(verdict="BROKEN", output=[f"killed    {NAMES[X - 2]}: tests failed: 3", "            " + OTHERS[0]]),
       expect=1, rule="2.4: a line of pytest's output that reads like a line of an entry cannot be told from one")
c.case("T05-output-ends-with-the-cut-mark", {"by-name-1.txt": BN([X])}, replace=PX(verdict="BROKEN", marks=["load"], output=["a line that was cut" + CUT, "2 failed"]),
       expect=0, rule="a marked output line that ends with the mark of a cut is read as a cut line: nothing either way")
c.case("T06-control-failed-output-reads-like-the-control", {"part-07-of-29-again.txt": P(7, "part-07-of-29-again.txt", LATER)},
       replace={7: P(7, control={"failed": True, "output": ["ok        control (no change): 592 tests passed", "1 failed"]})},
       expect=0, rule="the first line of the control is the control")
c.case("T07-control-failed-output-reads-like-entry-lines", {"part-07-of-29-again.txt": P(7, "part-07-of-29-again.txt", LATER)},
       replace={7: P(7, control={"failed": True, "output": [f"SURVIVED  {NAMES[69]}: all tests passed"]})},
       expect=0, rule="2.4: cannot be told from a line of an entry; it does not count (the control failed); 70 is killed when the part ran again")

# ---------------------------------------------------------------- U. cut lines (1.8, 2.4)
k7 = P(7, special={70: {"marks": ["load"]}})
cut_this_run = cut_text(k7, "this run: ", len("this run: 360 s, 26 samples at most 15.1 s apart, load at most 17.25, waited for a processor 0.3 s, memory available at least 8000 MB, out-of-memory kills 0, temporary directory at least 3700 MB free, configuration fi"), occurrence=3)
c.case("U01-this-run-line-marked-for-load-cut-at-configuration-fi-then-state-form", {"by-name-1.txt": BN(list(range(71, HIGH7 + 1)), start=LATER + 3000)},
       replace={7: cut_this_run + state_alone(R(part_name(7)), LATER, directories=["/tmp/tmpq3x9l2ab"])},
       expect=1, rule="2.4 (Q04 of the block): a line of an entry whose 'this run' line was cut has none: entry 70 runs again")
c.case("U01b-the-same-unmarked-at-the-end-of-the-file", {"by-name-1.txt": BN(list(range(71, HIGH7 + 1)), start=LATER + 3000)},
       replace={7: cut_text(k7, "this run: ", 200, mark=False, occurrence=3)},
       expect=1, rule="the last line without its end is a line that was cut; no state after")
stamp70 = utc(START[7] + 361 + 360 * 3)
cut_time = cut_text(k7, "| killed    " + NAMES[70], -12, occurrence=0)
c.case("U02-cut-inside-a-time-then-state-form", {"by-name-1.txt": BN(list(range(71, HIGH7 + 1)), start=LATER + 3000)},
       replace={7: cut_time + state_alone(R(part_name(7)), LATER, directories=["/tmp/tmpq3x9l2ab"])},
       expect=1, rule="2.4: a cut inside a time is a line that was cut, not a time that is none; entry 71 has no line")
c.case("U02b-the-same-and-70-by-name", {"by-name-1.txt": BN(list(range(70, HIGH7 + 1)), start=LATER + 3000)},
       replace={7: cut_time + state_alone(R(part_name(7)), LATER, directories=["/tmp/tmpq3x9l2ab"])},
       expect=0, rule="the record is read: 70 (marked) and 71 (cut) to 78 are killed by name")
bn = by_name(R("by-name-1.txt"), list(range(LOW7, HIGH7 + 1)), LATER).text()
cut_inside_quote = cut_text(bn, "command: ", len("command: ") + len(ENV) + 1 + len("/root/pytest-waves-check/stage-8/clone/tests/mutation_check.py") + 8)
c.case("U03-command-cut-inside-a-quote-of-a-run-by-name", {"by-name-1.txt": cut_inside_quote},
       expect=0, rule="2.4: the run did not start its check; nothing else changes")
pt = part(R("part-07-of-29-again.txt"), 7, PARTS, LATER).text()
cut_outside = cut_text(pt, "command: ", len("command: ") + len(ENV) + 1 + len(CHECK_PATH := "/root/pytest-waves-check/stage-8/clone/tests/mutation_check.py") + len(" --part 7/2"))
c.case("U04-command-cut-outside-a-quote-part-7-of-2", {"part-07-of-29-again.txt": cut_outside}, drop=[7],
       expect=1, rule="2.4: '--part 7/2' from '--part 7/29' would be refused by the check; the run did not start its check in any case: 68 to 78 missing")
cut_part1 = cut_text(part(R("part-01-of-29-again.txt"), 1, PARTS, LATER).text(), "command: ", len("command: ") + len(ENV) + 1 + len(CHECK_PATH) + len(" --part 1/2"))
c.case("U04b-command-cut-outside-a-quote-part-1-of-2", {"part-01-of-29-again.txt": cut_part1}, drop=[1],
       expect=1, rule="2.4: '--part 1/2' from '--part 1/29' must not hold entries 1 to 163: the run did not start its check")
c.case("U04c-command-cut-and-marked-then-a-state-form", {"part-01-of-29-again.txt": cut_part1 + state_alone(R("part-01-of-29-again.txt"), LATER + 100)},
       drop=[1], expect=1, rule="the same with a state alone after it")
st = P(7)
idx = st.rindex("\n    out-of-memory kills")
c.case("U05-state-after-cut-inside-its-indentation", replace={7: st[: idx + 3] + CUT + "\n"}, expect=1,
       rule="2.4: a state that was cut (inside the indentation of a line) is none: no state after")
c.case("U05b-the-same-then-the-state-form", replace={7: st[: idx + 3] + CUT + "\n" + state_alone(R(part_name(7)), START[8] - 30)}, expect=0,
       rule="the --state form gives the run its state after")
c.case("U05c-state-after-cut-inside-a-line-then-the-state-form", replace={7: st[: idx + 12] + CUT + "\n" + state_alone(R(part_name(7)), START[8] - 30)}, expect=0,
       rule="a state that was cut is none; the state form gives it")
c.case("U06-cut-mark-that-is-cut-itself", replace={7: cut_text(k7, "this run: ", 50, mark=False, occurrence=3) + CUT[:12]}, expect=1,
       rule="1.8: a mark that is cut leaves the line without its end: a line that was cut; no state after")
c.case("U06b-cut-mark-cut-then-marked-again-and-the-state-form", {"by-name-1.txt": BN(list(range(70, HIGH7 + 1)), start=LATER + 3000)},
       replace={7: cut_text(k7, "this run: ", 50, mark=False, occurrence=3) + CUT[:12] + CUT + "\n" + state_alone(R(part_name(7)), LATER, directories=["/tmp/tmpq3x9l2ab"])},
       expect=0, rule="the next run marks it again; 70 to 78 killed by name")
c.case("U07-header-cut-at-the-start-of-a-file", {"by-name-2.txt": "2026-12-16T09:00:00Z tests/mutation_part.py, form 4, a pa" + CUT + "\n" + BN([X], "by-name-2.txt", LATER + 9000)},
       expect=0, rule="the first line that was not cut is a command line of the script")
c.case("U08-cut-line-in-the-middle-utf8", {"by-name-1.txt": (BN([X]).encode()[:-200] + "é".encode()[:1] + CUT.encode() + b"\n" + state_alone(R("by-name-1.txt"), LATER + 5000).encode())},
       expect=0, rule="a line cut inside a character is a line that was cut, not a file that is no record")
c.case("U09-failed-line-after-a-cut-header", {"by-name-2.txt": BN([X], "by-name-2.txt", LATER) + "2026-12-16T09:00:00Z tests/mutation_part.py, form 4, a pa" + CUT + "\n" + utc(LATER + 30000) + " tests/mutation_part.py failed: the record cannot be written: [Errno 28] No space left on device\n"},
       expect=0, rule="the line of the failure of a later run whose first line was cut follows the run before: it changes nothing")

# ---------------------------------------------------------------- V. the lock, the 'not read' lines, the exit codes 3 and 4
unread = {"git status --porcelain --untracked-files=all:": "`git status --porcelain --untracked-files=all` ended with exit code 128: fatal: not a git repository"}
refused_unread = Run(R(part_name(7)), ["--part", "7/29"], START[7] - 200, unread=unread)
refused_unread.before().refuse("a command of the state could not be read: " + list(unread)[0] + " " + list(unread.values())[0])
c.case("V01-refused-for-a-command-not-read", replace={7: refused_unread.text() + P(7)}, expect=0, rule="1.4: a refusal; the part then ran")
c.case("V02-state-after-with-an-answer-not-read", replace={7: P(7, after={"unread": unread})}, expect=1, rule="2.7: a state after with such an answer is no state after")
c.case("V02b-the-same-then-the-state-form", replace={7: P(7, after={"unread": unread}) + state_alone(R(part_name(7)), START[8] - 30)}, expect=0,
       rule="2.12: the --state form gives the state after")
c.case("V03-started-with-the-option-and-a-command-not-read", replace={5: P(5, anyway=True, before={"unread": unread})}, expect=1,
       rule="the run with the option holds nothing (part 5 missing)")
c.case("V04-state-alone-not-read-between-the-run-and-a-good-state", {"by-name-1.txt": BN(rest7)},
       replace={7: killed7 + state_alone(R(part_name(7)), START[8] - 40, unread=unread) + state_alone(R(part_name(7)), START[8] - 20)},
       expect=0, rule="2.12: a state alone that is none in between does not prevent the first state alone that is a state")
c.case("V05-header-of-the-state-form-alone-between", {"by-name-1.txt": BN(rest7)},
       replace={7: killed7 + "\n".join(state_alone(R(part_name(7)), START[8] - 40).split("\n")[:1]) + "\n" + state_alone(R(part_name(7)), START[8] - 20)},
       expect=0, rule="2.12 [u1-state]: a command line of the --state form without a state in between does not prevent it")
c.case("V06-refused-start-between-the-run-and-the-state-form", {"by-name-1.txt": BN(rest7)},
       replace={7: killed7 + twice.text().replace(utc(START[7] - 120), utc(START[8] - 50)) + state_alone(R(part_name(7)), START[8] - 20)},
       expect=0, rule="2.12: a start that was refused in between does not prevent it")
f7 = P(7, stop_after=72, end="failed")
c.case("V07-exit-3-the-script-failed-then-state-form-rest-by-name", {"by-name-1.txt": BN(rest7)},
       replace={7: f7 + state_alone(R(part_name(7)), START[8] - 30)}, expect=0, rule="1.8: a failure of the script: the state form, the rest by name")
c.case("V07b-exit-3-without-the-state-form", {"by-name-1.txt": BN(rest7)}, replace={7: f7}, expect=1, rule="no state after")
c.case("V08-exit-4-check-ended-with-exit-code-2", {"by-name-1.txt": BN(list(range(74, HIGH7 + 1)))},
       replace={7: P(7, stop_after=73, finish={"exit_code": 2, "counts": False})}, expect=0,
       rule="1.8: the check ended otherwise (exit code 2): the lines of the check stand, the rest by name")
c.case("V09-a-run-that-did-not-start-early-cut", {"early-cut.txt": Run(R("early-cut.txt"), ["--part", "7/29"], LATER).before().line("cut off by signal 15").text()},
       expect=0, rule="a signal before the check started: a run that did not start its check, named without a report")
c.case("V10-run-started-between-the-last-line-and-the-state-form",
       {"by-name-1.txt": BN(rest7, start=START[8] - 300)},
       replace={7: killed7 + state_alone(R(part_name(7)), START[8] + 100, directories=["/tmp/tmpq3x9l2ab"])},
       expect=0, rule="2.12: named with a report; the exit code does not change")

# ---------------------------------------------------------------- W. empty files, older records, helper runs, states elsewhere
c.case("W01-empty-file-alone", {"empty.txt": ""}, base=False, expect=1, rule="an empty file holds no run: nothing is held")
old_form = P(7).split("\n")
old_form[0] = old_form[0].replace("tests/mutation_part.py, form 4, a part: ", "tests/mutation_part.py, a part: ")
assert "form" not in old_form[0][:60]
c.case("W02-record-of-2884f2d-header", replace={7: "\n".join(old_form)}, expect=2, rule="2.7: a record of an older tests/mutation_part.py")
form2 = P(7).replace("tests/mutation_part.py, form 4, ", "tests/mutation_part.py, form 2, ", 1)
assert "form 2, " in form2[:80]
c.case("W03-record-of-form-2", replace={7: form2}, expect=2, rule="a first line that names another form")
c.case("W04-record-of-form-3", replace={7: P(7).replace("tests/mutation_part.py, form 4, ", "tests/mutation_part.py, form 3, ", 1)}, expect=2, rule="1.4: form 3 is of an older tests/mutation_part.py")
c.case("W04b-record-of-form-5", replace={7: P(7).replace("tests/mutation_part.py, form 4, ", "tests/mutation_part.py, form 5, ", 1)}, expect=2, rule="another form")
c.case("W04c-form-3-header-in-a-later-run-of-a-record", replace={7: P(7) + state_alone(R(part_name(7)), START[8] - 30).replace("form 4, ", "form 3, ", 1)},
       expect=2, rule="a first line of form 3 is a line in no form of form 4")
hidden3 = P(7).replace("hidden from git status (files marked assume-unchanged or skip-worktree, and untracked files that git ignores, but those below __pycache__/ and src/pytest_waves.egg-info/):", "hidden from git status (assume-unchanged, skip-worktree, ignored other than by a .gitignore file):")
c.case("W04d-form-4-with-the-hidden-key-of-form-3", replace={7: hidden3}, expect=1, rule="1.4: a state with the old key is none: no state before, no state after, no line counts")
c.case("W05-record-of-32206b2-begins-with-its-state", replace={7: P(7).split("\n", 1)[1]}, expect=2, rule="the first line is its state before")
unmarked = "\n".join(line.replace(" | ", " ", 1) if " | " in line[:23] else line for line in P(7).split("\n"))
c.case("W06-lines-of-the-check-without-their-mark", replace={7: unmarked}, expect=2, rule="1.10: a line in no form")
old_after = P(7).replace("state after\n    commit:", "state after\n    commit:")
old_after = old_after.rsplit("variables taken out of the environment:", 1)
c.case("W07-state-after-with-the-wording-of-2884f2d", replace={7: old_after[0] + "variables of the list that are set in the environment of this command:" + old_after[1]},
       expect=1, rule="1.6: a state after with the other wording is none: no state after (not form 4)")
c.case("W08-tempdir-trial-beside", {"trial.txt": BN([X], "trial.txt", LATER, special={X: {"verdict": "SURVIVED"}}, helper="tempdir", given="/root/trial/sub")},
       expect=0, rule="2.7: a trial is listed and used in no rule")
c.case("W08b-tempdir-trial-part-instead", {"trial.txt": part(R("trial.txt"), 7, PARTS, LATER, helper="tempdir", given="/root/trial/sub").text()},
       drop=[7], expect=1, rule="a trial holds nothing")
c.case("W09-tempdir-state-alone-after-a-killed-part", {"by-name-1.txt": BN(rest7)},
       replace={7: killed7 + state_alone(R(part_name(7)), START[8] - 30, helper="tempdir", given="/root/trial/sub")},
       expect=1, rule="2.7: a state alone written through the helper is the state after of a trial only")
c.case("W09b-tempdir-state-alone-then-a-real-state-form", {"by-name-1.txt": BN(rest7)},
       replace={7: killed7 + state_alone(R(part_name(7)), START[8] - 40, helper="tempdir", given="/root/trial/sub") + state_alone(R(part_name(7)), START[8] - 20)},
       expect=None, rule="open: is a state alone of the helper passed over, or does it prevent the later one?")
c.case("W10-state-alone-outside-tmp-as-the-state-after", {"by-name-1.txt": BN(rest7)},
       replace={7: killed7 + state_alone(R(part_name(7)), START[8] - 30, temporary="/var/tmp", note="not-tmp")},
       expect=0, rule="2.7: taken all the same, named with a report")
c.case("W11-deadlock-trial-beside", {"deadlock.txt": by_name(R("deadlock.txt"), [], LATER, arguments=["--part", "1/1"], helper="deadlock",
                                                             first="part 1/1: entries 1 to 326 of the 326 selected", end="cut").text()},
       expect=0, rule="2.5: every run of the helper is a trial; nothing to run again by name; its directory is named")
c.case("W12-option-run-states-show-a-file-and-a-tree", {"anyway.txt": BN([X], "anyway.txt", LATER, anyway=True, before={"files": ["/tmp/tox.ini"], "status": ["?? x"]}, after={"files": ["/tmp/tox.ini"], "status": ["?? x"]})},
       expect=0, rule="2.11: what its states show of the machine is named without a report; nothing for its lines")

# ---------------------------------------------------------------- Y. the checkout and the command line
c.case("Y01-checkout-not-clean", checkout=HERE / "clones" / "dirty", expect=2, rule="4.4: the tree of its checkout is not clean")
c.case("Y02-checkout-hides-a-file-by-exclude", checkout=HERE / "clones" / "hidden", expect=2, rule="4.4: read as the command of a part reads it")
c.case("Y03-checkout-assume-unchanged", checkout=HERE / "clones" / "assume", expect=2, rule="4.4: read as the command of a part reads it")
c.case("Y04-no-tests-argument", extra=[], expect=2, rule="a command line that is not understood")
c.case("Y05-no-git-on-the-path", env={"PATH": "/nonexistent"}, expect=2, rule="2.4: git cannot be run: exit code 2, one line, no traceback")
c.case("Y06-tests-not-a-number", extra=["--tests", "many"], expect=2, rule="a command line that is not understood")

# ---------------------------------------------------------------- Z. after reading the script of ea6c291
partial_copy = killed7[: -40]
assert not partial_copy.endswith("\n")
c.case("Z01-copy-made-while-the-part-wrote-its-last-line", {"copy-while-running.txt": partial_copy, "by-name-1.txt": BN(rest7)},
       replace={7: killed7 + state_alone(R(part_name(7)), START[8] - 30, directories=["/tmp/tmpq3x9l2ab"])},
       expect=2, rule="2.3: a copy made while the part ran: the lines of one are the beginning of the other's")
filled = cut_text(killed7, "this run: ", 60, mark=False, occurrence=4)
c.case("Z02-copy-before-the-state-form-of-a-record-that-filled", {"copy-before-state.txt": filled, "by-name-1.txt": BN(list(range(71, HIGH7 + 1)))},
       replace={7: filled + CUT + "\n" + state_alone(R(part_name(7)), START[8] - 30, directories=["/tmp/tmpq3x9l2ab"])},
       expect=2, rule="2.3 [N07]: a copy made before the --state form, of a record whose last line was cut and is marked since")
c.case("Z02b-the-same-without-the-copy", {"by-name-1.txt": BN(list(range(71, HIGH7 + 1)))},
       replace={7: filled + CUT + "\n" + state_alone(R(part_name(7)), START[8] - 30, directories=["/tmp/tmpq3x9l2ab"])},
       expect=0, rule="the record alone: 71 (its 'this run' line cut) and 72 to 78 killed by name")
c.case("Z03-this-run-line-before-the-failing-tests", replace=PX(this_run_first=True), expect=0,
       rule="plan line 221: the failing tests that follow the line of an entry killed (a 'this run' line between them)")
again_cut = cut_text(part(R("part-07-of-29-again.txt"), 7, PARTS, LATER).text(), "command: ", len("command: ") + 20)
c.case("Z04-did-not-start-then-run-again-in-a-record-of-its-own",
       {"part-07-of-29-again.txt": again_cut, "part-07-of-29-again-2.txt": P(7, "part-07-of-29-again-2.txt", LATER + 4000)},
       expect=0, rule="2.4: named as one that did not start until a run of the same command has started its check (exit code unchanged)")
c.case("Z05-stale-alone-in-a-run-by-name-of-3.8.0", {"xdist-3.8.0-1.txt": BN([117], "xdist-3.8.0-1.txt", special={117: {"verdict": "STALE"}}, **ENV380)},
       expect=1, rule="plan line 200: a line STALE of a run with 3.8.0 reports its entry")
c.case("Z06-empty-list-of-words-part-1-of-1", {"whole-1-of-1.txt": part(R("whole-1-of-1.txt"), 1, 1, START[1] - 50000).text()}, base=False,
       expect=0, rule="--part 1/1 without words is a part of the whole list: it holds every entry")
same_second = BN([X], start=START[KX] + 1, special={X: {"took": 360 * (X - bounds(KX, PARTS)[0] + 1) - 1}})
c.case("Z07a-same-second-run-again-named-by-name-1", {"by-name-1.txt": same_second}, replace=PX(**two), expect=0,
       rule="2.3: in one second by the start of their runs: the part's line meets the rule and is first; the run again counts")
c.case("Z07b-same-second-the-same-run-again-named-z-run-again", {"z-run-again.txt": same_second}, replace=PX(**two), expect=0,
       rule="2.3: the same records as Z07a, one renamed: the name decides nothing")

# ================================================================ new for e8d91e0
# ---------------------------------------------------------------- AA. the line of a failure of the script (2.1, 1.5)
fail_before = P(7, control=False, end="failed-state")
c.case("AA01-part-failed-before-its-control", replace={7: fail_before}, expect=1,
       rule="2.1: a failure before the control is a control that failed: no line counts; find the cause, run the part again")
c.case("AA02-the-same-and-the-part-again", {"part-07-of-29-again.txt": P(7, "part-07-of-29-again.txt", LATER)}, replace={7: fail_before}, expect=0,
       rule="the part ran again: its lines count")
c.case("AA03-the-same-and-its-entries-by-name", {"by-name-1.txt": BN(list(range(LOW7, HIGH7 + 1)))}, replace={7: fail_before}, expect=0,
       rule="as C13: what is to be dealt with does not change the exit code; the part holds its entries, each killed by name")
fail_after = P(7, stop_after=72, end="failed-state")
c.case("AA04-part-failed-after-its-control", replace={7: fail_after}, expect=1,
       rule="2.1: reported (the work stops); the lines of 68 to 72 count; 73 to 78 have no line: named")
c.case("AA05-the-same-and-73-to-78-by-name", {"by-name-1.txt": BN(rest7)}, replace={7: fail_after}, expect=0,
       rule="2.1: the lines before the failure count; the report does not change the exit code")
aa06 = part(R(part_name(7)), 7, PARTS, START[7], end="none")
aa06.check("11 killed, 0 SURVIVED, 0 STALE, 0 BROKEN").line("exit code: 0").failed("RuntimeError('the list of the processes in the state after')")
c.case("AA06-failed-in-the-state-after", replace={7: aa06.text()}, expect=1,
       rule="1.5: a failure in the state after leaves no state after: no line counts; reported (after its control)")
c.case("AA07-the-same-and-the-state-form", replace={7: aa06.text() + state_alone(R(part_name(7)), START[8] - 30)}, expect=0,
       rule="the --state form gives the state after; reported only")
aa08 = part(R(part_name(7)), 7, PARTS, START[7], end="none")
aa08.check("11 killed, 0 SURVIVED, 0 STALE, 0 BROKEN").line("exit code: 0").failed_state("RuntimeError('after the exit code')")
c.case("AA08-failed-after-the-exit-code-with-its-state", replace={7: aa08.text()}, expect=0,
       rule="1.5: a failure after the check ended ends no process; the state after is written; reported")
aa09 = Run(R("part-07-of-29-again.txt"), ["--part", "7/29"], LATER)
aa09.before().failed()
c.case("AA09-failed-before-the-command-line", {"part-07-of-29-again.txt": aa09.text()}, expect=0,
       rule="a run that did not start its check (a failure before its command: line): named without a report")
aa10 = part(R(part_name(7)), 7, PARTS, START[7], control=False, end="none")
aa10.line("exit code: 2").line("the check ended otherwise, with exit code 2: tests/mutation_part.py exits with 4").failed("RuntimeError('the state after')")
c.case("AA10-Q2-exit-code-before-the-control-then-a-failure-in-the-state-after", replace={7: aa10.text()}, expect=1,
       rule="Q2: a control missing because the check ended: no line counts; whether the failure is reported is Q2")
c.case("AA11-Q2-and-the-part-again", {"part-07-of-29-again.txt": P(7, "part-07-of-29-again.txt", LATER)}, replace={7: aa10.text()}, expect=0,
       rule="Q2: the part ran again")
c.case("AA12-run-by-name-failed-before-its-control", {"by-name-1.txt": BN([X], control=False, end="failed-state")}, expect=0,
       rule="2.1: a control that failed, of a run by name: run it again; the base stands")
c.case("AA13-run-by-name-failed-after-its-control", {"by-name-1.txt": BN([X - 1, X], special={X: None}, end="failed-state")}, expect=0,
       rule="2.1: reported; the line of 264 counts; 265 has its line in its part")
c.case("AA14-failure-after-the-control-in-a-trial", {"trial.txt": BN([X], "trial.txt", helper="inject:reader", end="failed-state")}, expect=0,
       rule="2.5: a trial is used in no rule: its failure is not reported")
c.case("AA15-failure-after-the-control-with-the-option", {"anyway.txt": BN([X], "anyway.txt", anyway=True, end="failed-state")}, expect=0,
       rule="a run with the option is used in no rule")
c.case("AA16-part-failed-before-its-control-without-a-state-after", replace={7: P(7, control=False, end="failed")}, expect=1,
       rule="2.1: the failure line takes precedence over a cut-off: a control that failed, no state after")
c.case("AA17-part-failed-before-its-first-line", replace={7: P(7, first=False, control=False, end="failed-state")}, expect=1,
       rule="2.1: a failure right after the command: line: a control that failed")
aa18 = Run(R("part-07-of-29-again.txt"), ["--part", "7/29"], LATER)
aa18.header().failed()
c.case("AA18-failed-before-the-state-before", {"part-07-of-29-again.txt": aa18.text()}, expect=0,
       rule="a run that did not start its check; no state before: named without a report")

# ---------------------------------------------------------------- AB. a part cut off before its control (4.1)
cut_before = P(7, control=False, end="cut")
c.case("AB01-part-cut-off-before-its-control", replace={7: cut_before}, expect=1,
       rule="4.1: plan line 199: its entries without a line run by name (68 to 78 named)")
c.case("AB02-the-same-and-68-to-78-by-name", {"by-name-1.txt": BN(list(range(LOW7, HIGH7 + 1)))}, replace={7: cut_before}, expect=0,
       rule="4.1: nothing to be dealt with once the entries have lines that count")
killed_before = P(7, control=False, end="kill")
c.case("AB03-part-killed-before-its-control", replace={7: killed_before}, expect=1, rule="4.1: entries named; no state after")
c.case("AB04-the-same-state-form-and-by-name", {"by-name-1.txt": BN(list(range(LOW7, HIGH7 + 1)))},
       replace={7: killed_before + state_alone(R(part_name(7)), START[8] - 30, directories=["/tmp/tmpq3x9l2ab"])}, expect=0,
       rule="4.1 (N05 with a first line)")
filled_before = cut_text(P(7, control=False, end="kill"), "| part 7/29", 8, mark=False)
c.case("AB05-record-filled-before-the-control-state-form-and-by-name", {"by-name-1.txt": BN(list(range(LOW7, HIGH7 + 1)))},
       replace={7: filled_before + CUT + "\n" + state_alone(R(part_name(7)), START[8] - 30)}, expect=0,
       rule="4.1: a record that filled before the control, which its cut line shows, is cut off")
failed_ctl = P(7, control={"failed": True})
again_cut = part(R("part-07-of-29-again.txt"), 7, PARTS, LATER, control=False, end="cut").text()
c.case("AB06-Q1-control-failed-then-again-cut-off-before-its-control", {"part-07-of-29-again.txt": again_cut},
       replace={7: failed_ctl}, expect=1, rule="4.1: the run again names 68 to 78 and its directory, and clears the failed control")
c.case("AB07-Q1-the-same-and-68-to-78-by-name", {"part-07-of-29-again.txt": again_cut, "by-name-1.txt": BN(list(range(LOW7, HIGH7 + 1)), start=LATER + 9000)},
       replace={7: failed_ctl}, expect=0, rule="4.1: the run again clears the failed control whatever its control; nothing listed for part 7")
c.case("AB08-2.12a-part-ok-then-again-cut-off-before-its-control", {"part-07-of-29-again.txt": again_cut}, expect=1,
       rule="2.1: 2.12a names the entries to run by name until they have a later line that counts")
c.case("AB09-2.12a-and-by-name", {"part-07-of-29-again.txt": again_cut, "by-name-1.txt": BN(list(range(LOW7, HIGH7 + 1)), start=LATER + 9000)},
       expect=0, rule="2.1: nothing to run again once they have lines that count")
c.case("AB10-part-ended-with-an-exit-code-before-its-control", replace={7: P(7, control=False, end="exit2")}, expect=1,
       rule="2.1 [C14]: a control that failed: the part runs again; entries not named one by one")
c.case("AB11-the-same-and-the-entries-by-name", {"by-name-1.txt": BN(list(range(LOW7, HIGH7 + 1)))},
       replace={7: P(7, control=False, end="exit2")}, expect=0, rule="as C13")
ab12 = started(R(part_name(7)), ["--part", "7/29"], START[7])
ab12.out.pop()  # the sample after the command: line is not taken yet
ab12.line("cut off by signal 15")
c.case("AB12-part-cut-off-in-the-moment-after-its-command-line", replace={7: ab12.text()}, expect=1,
       rule="the early handler right after the command: line: cut off before the control, no state after")
c.case("AB13-part-with-3.8.0-cut-off-before-its-control-beside", {"xdist-part-07.txt": part(R("xdist-part-07.txt"), 7, PARTS, LATER, control=False, end="cut", **ENV380).text()},
       expect=0, rule="a part with 3.8.0 holds nothing and is not named by its entries")
c.case("AB14-part-cut-off-after-its-first-line-entries-by-name-earlier",
       {"by-name-1.txt": BN(list(range(LOW7, HIGH7 + 1)), start=START[1] - 9000)}, replace={7: cut_before}, order="files-first", expect=1,
       rule="4.1: 'until they have a line that counts after that run started': the earlier lines do not clear it")
c.case("AB15-run-by-name-3.9.0-killed-before-its-control", {"by-name-1.txt": BN([X], control=False, end="kill")}, expect=0,
       rule="2.1: nothing is named for that run (no state after is named)")
c.case("AB16-whole-list-cut-off-before-its-control", {"whole.txt": started(R("whole.txt"), [], LATER).cut().text()}, expect=1,
       rule="4.1: a run of the whole list cut off before its control: every entry named")

# ---------------------------------------------------------------- AC. a run by name with pytest-xdist 3.8.0 that was cut off (2.1)
x380_cut_before = BN([117, 119], "xdist-3.8.0-1.txt", control=False, end="cut", **ENV380)
x380_cut_after = BN([117, 119], "xdist-3.8.0-1.txt", special={119: None}, end="cut", **ENV380)
x380_done = BN([117, 119], "xdist-3.8.0-2.txt", start=LATER + 9000, **ENV380)
x390_done = BN([117, 119], "by-name-2.txt", start=LATER + 9000)
c.case("AC01-380-cut-off-before-its-control", {"xdist-3.8.0-1.txt": x380_cut_before}, expect=0, rule="2.1: named 'run it again with 3.8.0'; the exit code does not change")
c.case("AC02-380-cut-off-after-its-control", {"xdist-3.8.0-1.txt": x380_cut_after}, expect=0, rule="2.1: named as well")
c.case("AC03-380-cut-then-380-again", {"xdist-3.8.0-1.txt": x380_cut_before, "xdist-3.8.0-2.txt": x380_done}, expect=0, rule="2.1: cleared")
c.case("AC04-380-cut-then-390-again", {"xdist-3.8.0-1.txt": x380_cut_before, "by-name-2.txt": x390_done}, expect=0, rule="2.1: not cleared")
c.case("AC05-380-again-before-the-cut", {"xdist-3.8.0-1.txt": BN([117, 119], "xdist-3.8.0-1.txt", start=LATER + 20000, control=False, end="cut", **ENV380),
                                         "xdist-3.8.0-2.txt": x380_done}, expect=0, rule="block 'a later run' vs plan 'a run': the earlier run does not clear it by the block")
c.case("AC06-380-failed-after-its-control", {"xdist-3.8.0-1.txt": BN([117, 119], "xdist-3.8.0-1.txt", special={119: None}, end="failed-state", **ENV380)},
       expect=0, rule="reported; whether it is also cut off for the 3.8.0 naming is a choice")
c.case("AC07-380-cut-then-380-again-with-the-option", {"xdist-3.8.0-1.txt": x380_cut_before,
                                                       "xdist-3.8.0-2.txt": BN([117, 119], "xdist-3.8.0-2.txt", start=LATER + 9000, anyway=True, **ENV380)},
       expect=0, rule="not cleared by a run with the option")

# ---------------------------------------------------------------- AD. copies (2.2)
full7 = P(7)
cmd_at = full7.index(" command: ")
c.case("AD01-copy-cut-in-its-command-line", {"copy.txt": full7[: cmd_at + 40]}, expect=2, rule="2.2 (widened): a copy made before the check started")
c.case("AD02-copy-of-the-header-alone", {"copy.txt": full7.split("\n", 1)[0] + "\n"}, expect=2, rule="2.2 (widened): a copy holding only the header")
c.case("AD03-copy-cut-in-the-state-before", {"copy.txt": full7[: full7.index("    python -m pip list:") + 10]}, expect=2, rule="2.2 (widened)")
c.case("AD03b-copy-cut-in-the-state-before-given-first", {"copy.txt": full7[: full7.index("    python -m pip list:") + 10]}, order="files-first", expect=2, rule="2.2")
broken_u = P(KX, special={X: {"verdict": "BROKEN", "marks": ["load"], "output": ["déjà vu: the output of pytest", "2 failed"]}})
inside = broken_u.encode().index("déjà".encode()) + 2  # inside the two bytes of the e with an accent
c.case("AD04-copy-cut-inside-a-character", {"copy.txt": broken_u.encode()[:inside], "by-name-1.txt": BN([X])}, replace={KX: broken_u}, expect=2,
       rule="2.2 (widened): a line cut inside a character")
c.case("AD04b-the-record-alone", {"by-name-1.txt": BN([X])}, replace={KX: broken_u}, expect=0, rule="the record without the copy")
retry = Run(R(part_name(7)), ["--part", "7/29"], START[7])
retry.header()
c.case("AD05-killed-after-its-first-line-and-its-retry-in-one-record", replace={7: retry.text() + full7}, expect=0,
       rule="2.2: two runs at two places of a record of which one did not start its check are two runs")
c.case("AD05b-killed-after-its-state-before-and-its-retry", replace={7: Run(R(part_name(7)), ["--part", "7/29"], START[7]).before().text() + full7}, expect=0,
       rule="2.2: the same")
c.case("AD06-the-retry-record-and-a-copy-of-its-killed-run", {"copy.txt": retry.text()}, replace={7: retry.text() + full7}, expect=2,
       rule="2.2: the copy (did not start) is the beginning of the retry (started), in another file: the same run")
header_only = Run(R("part-07-of-29-again.txt"), ["--part", "7/29"], LATER).header().text()
c.case("AD07-two-copies-neither-started", {"part-07-of-29-again.txt": header_only, "copy.txt": header_only}, expect=None,
       rule="open (choice twice_unstarted): two runs that did not start, in two files")
c.case("AD08-the-same-run-twice-in-one-record-the-second-cut-before-the-check", replace={7: full7 + full7[: cmd_at + 40] + CUT + "\n"}, expect=0,
       rule="2.2: two places of a record, one did not start: two runs")
c.case("AD09-copy-cut-inside-the-last-line-marked-later", {"copy.txt": killed7[:-15]},
       replace={7: killed7[:-15] + CUT + "\n" + state_alone(R(part_name(7)), START[8] - 30, directories=["/tmp/tmpq3x9l2ab"])}, expect=2,
       rule="2.2: a beginning of the other's line with the mark taken off")
c.case("AD10-copy-whose-cut-line-is-not-a-beginning", {"copy.txt": killed7[:-40] + "XYZ"},
       replace={7: killed7 + state_alone(R(part_name(7)), START[8] - 30, directories=["/tmp/tmpq3x9l2ab"])}, expect=None,
       rule="a copy whose cut line differs: not 'their beginning' (a changed record); two runs, the copy with no state after")

# ---------------------------------------------------------------- AE. the order across records (2.3)
z_same = BN([X], start=START[KX] + 1, special={X: {"took": 360 * (X - bounds(KX, PARTS)[0] + 1) - 1}})
c.case("AE01-I03-renamed", {"z-run-again.txt": z_same}, replace=PX(**two), order="files-first", expect=0, rule="2.3")
part24 = P(KX, special={X: two})
twin = P(KX, special={X: {}}).replace(R(part_name(KX)), R(part_name(KX)))
c.case("AE02a-full-tie-twin-named-a", {"a-twin.txt": twin}, replace={KX: part24}, expect=0,
       rule="2.3: two runs of the same start, place and first line, X's lines differ: no rule orders them (compare AE02b)")
c.case("AE02b-full-tie-twin-named-z", {"z-twin.txt": twin}, replace={KX: part24}, expect=0,
       rule="2.3: the same records as AE02a, the twin renamed: the name must decide nothing")
x380p1 = part(R(part_name(1)), 1, PARTS, START[1], **ENV380).text()
p2same = part(R(part_name(2)), 2, PARTS, START[1]).text()
p1of28 = part(R("part-01-of-28.txt"), 1, 28, LATER).text()
c.case("AE03a-measure-in-one-second-file-aa", {"aa-part-01.txt": x380p1, "part-02-of-29.txt": p2same, "part-01-of-28.txt": p1of28}, drop=[1, 2], expect=None,
       rule="2.3: two runs without words of one second, one with 3.8.0: the measure by what the records hold, not by the names (compare AE03b)")
c.case("AE03b-measure-in-one-second-file-zz", {"zz-part-01.txt": x380p1, "part-02-of-29.txt": p2same, "part-01-of-28.txt": p1of28}, drop=[1, 2], expect=None,
       rule="2.3: the same records as AE03a, one renamed: the name must decide nothing")

# ---------------------------------------------------------------- AF. a run that did not start its check (2.4)
nostart = cut_text(part(R("part-07-of-29-again.txt"), 7, PARTS, LATER).text(), "command: ", 20)
c.case("AF01-did-not-start-with-the-option", {"anyway.txt": cut_text(part(R("anyway.txt"), 7, PARTS, LATER, anyway=True).text(), "command: ", 20)},
       expect=0, rule="2.4 (4.3): a run with the option that did not start is not named")
c.case("AF02-did-not-start-trial", {"trial.txt": cut_text(part(R("trial.txt"), 7, PARTS, LATER, helper="part").text(), "command: ", 20)},
       expect=0, rule="2.4: a trial that did not start is not named")
c.case("AF03-did-not-start-then-other-cores", {"part-07-of-29-again.txt": nostart,
                                                "part-07-of-29-again-2.txt": P(7, "part-07-of-29-again-2.txt", LATER + 4000, options=["--nice", "-10", "--cores", "4-6"])},
       expect=0, rule="2.4: other options do not clear it (lists only)")
c.case("AF04-did-not-start-with-3.8.0-then-3.9.0", {"xdist-3.8.0-1.txt": cut_text(BN([117], "xdist-3.8.0-1.txt", **ENV380), "command: ", 20),
                                                    "by-name-2.txt": BN([117], "by-name-2.txt", LATER + 9000)},
       expect=0, rule="2.4: another Python does not clear it (the rejected alternative)")
c.case("AF05-did-not-start-then-the-same-with-another-script-path", {"part-07-of-29-again.txt": nostart,
                                                                     "part-07-of-29-again-2.txt": P(7, "part-07-of-29-again-2.txt", LATER + 4000, script="./tests/mutation_part.py")},
       expect=0, rule="2.4: the Python, the options and the arguments: the same (the path of the script is not among them)")

# ---------------------------------------------------------------- AG. trials (2.5)
c.case("AG01-inject-trial-beside", {"trial.txt": BN([X], "trial.txt", helper="inject:reader", special={X: {"verdict": "SURVIVED"}})}, expect=0, rule="2.5")
c.case("AG02-part-trial-instead-of-part-7", {"trial.txt": part(R("trial.txt"), 7, PARTS, LATER, helper="part").text()}, drop=[7], expect=1, rule="2.5: a trial holds nothing")
c.case("AG03-conditions-trial-beside", {"trial.txt": part(R("trial.txt"), 7, PARTS, LATER, helper="conditions", given="/root/trial", special={70: {"marks": ["load"]}}).text()},
       expect=0, rule="2.5")
c.case("AG04-deadlock-trial-cut-before-its-control", {"deadlock.txt": by_name(R("deadlock.txt"), [], LATER, arguments=["--part", "1/1"], helper="deadlock", control=False, end="cut").text()},
       expect=0, rule="2.5: c-deadlock: nothing named")

# ---------------------------------------------------------------- AH. STALE (2.6)
nobefore = BN([X], "by-name-1.txt", special={X: {"verdict": "STALE"}})
nobefore = nobefore.replace(nobefore[nobefore.index("\n") + 1 : nobefore.index(" command: ") - 20], "", 1)
c.case("AH01-stale-in-a-run-without-a-state-before", {"by-name-1.txt": nobefore}, expect=1,
       rule="4.6: read as a run of the commit of the check for its line STALE: reported, the entry without a verdict; 4.8: and the run reported")
c.case("AH02-stale-alone-of-the-commit", replace=PX(verdict="STALE"), expect=1, rule="2.6: reported")
c.case("AH03-stale-of-another-commit-and-killed-there", {"old.txt": BN([X], "old.txt", start=START[1] - 9000, special={X: {"verdict": "STALE"}}, commit=OTHER_COMMIT),
                                                         "old2.txt": BN([X], "old2.txt", start=START[1] - 5000, commit=OTHER_COMMIT)}, expect=0, rule="2.6: listed only")

# ---------------------------------------------------------------- AJ. the line of a signal after the end of the check (1.6)
aj = part(R(part_name(7)), 7, PARTS, START[7]).late(15)
c.case("AJ01-late-signal-line-after-the-state-after", replace={7: aj.text()}, expect=0, rule="1.6: the run ended normally; its lines count")
aj2 = part(R(part_name(7)), 7, PARTS, START[7], end="none")
aj2.check("11 killed, 0 SURVIVED, 0 STALE, 0 BROKEN").line("exit code: 0").late(15)
c.case("AJ02-late-signal-line-without-a-state-after", replace={7: aj2.text()}, expect=1, rule="a changed record: no state after, no line counts")
c.case("AJ03-late-signal-line-wrong-number", replace={7: aj.text().replace("exits with 143", "exits with 142")}, expect=2, rule="a line in no form that the script writes")

# ---------------------------------------------------------------- AK. the early handler
ak1 = Run(R("part-07-of-29-again.txt"), ["--part", "7/29"], LATER)
ak1.header().line("cut off by signal 15")
c.case("AK01-cut-off-before-the-state-before", {"part-07-of-29-again.txt": ak1.text()}, expect=0, rule="1.6: a run that did not start its check")
ak2 = Run(R("anyway.txt"), ["--part", "7/29"], LATER, anyway=True)
ak2.before(status=["?? x"]).although("the tree is not clean").line("cut off by signal 15")
c.case("AK02-option-cut-off-before-the-command", {"anyway.txt": ak2.text()}, expect=0, rule="a run with the option that did not start: not named")
ak3 = Run(R(part_name(7)), ["--part", "7/29"], START[7] - 300)
ak3.before(status=["?? x"]).refuse("the tree is not clean").line("cut off by signal 15")
c.case("AK03-refused-then-cut-off", replace={7: ak3.text() + full7}, expect=0, rule="a refusal whose handler took a signal: a refused start")

# ---------------------------------------------------------------- AL. the checkout (1.4, 1.6)
for name, expect, rule in (
    ("skip", 2, "1.4: marked skip-worktree"), ("ugitignore", 2, "1.4: an untracked .gitignore that ignores itself"),
    ("egginfo", 2, "1.4: tests/x.egg-info/"), ("pycache", 0, "1.4: only __pycache__/ and src/pytest_waves.egg-info/"),
    ("pytestcache", 2, "1.4: .pytest_cache/"), ("emptydist", 2, "4.4: an empty ignored directory, named by git as one entry, counts as a whole"),
    ("buildpycache", 2, "4.4: an ignored build/ that holds only a __pycache__/ counts as a whole"),
    ("pycacheonly", 2, "4.4: an untracked tests/gone/ that holds only a __pycache__/: git names it, a whole"),
    ("emptydir", 0, "4.4: an empty directory that nothing ignores is not named"),
    ("besideempty", 0, "4.4: tests/gone2/ whose __pycache__/ stands beside an empty directory: git names the __pycache__/ alone"),
    ("egginfodir", 0, "4.4: src/pytest_waves.egg-info/ passes"),
    ("venvpycache", 2, "4.4: an ignored .venv/ that holds only a __pycache__/"),
    ("emptylist", 2, "4.3: a list without an entry (MUTATIONS = [] before the main, committed)"),
    ("emptylist2", 2, "4.3: a list without an entry (MUTATIONS = [] after the main, committed)"),
    ("claude", 2, "4.2: .claude/settings.local.json"), ("statuserr", 2, "1.6: git status that writes to its error output is not read"),
    ("venvin", 2, "1.4: an environment inside the clone"),
):
    c.case(f"AL-{name}", checkout=HERE / "clones" / name, expect=expect, rule=rule)
c.case("AL-gitdir-of-another-clone", env={"GIT_DIR": str(HERE / "clones" / "other" / ".git"), "GIT_WORK_TREE": str(HERE / "clones" / "other")},
       expect=0, rule="1.6: the variables of git are taken out: the checkout is read, not the other clone")

# ---------------------------------------------------------------- AN. git status with error output in a state (1.6)
errwarn = {"git status --porcelain --untracked-files=all:": "`git -c core.fsmonitor=false status --porcelain --untracked-files=all` wrote to its error output: hint: Support for <GIT_DIR>/info/grafts is deprecated"}
c.case("AN01-state-after-git-status-wrote-to-its-error-output", replace={7: P(7, after={"unread": errwarn})}, expect=1, rule="1.6: not read: no state after")
c.case("AN02-the-same-and-the-state-form", replace={7: P(7, after={"unread": errwarn}) + state_alone(R(part_name(7)), START[8] - 30)}, expect=0, rule="the --state form")
c.case("AN03-state-before-git-status-wrote-to-its-error-output-and-started", replace={7: P(7, before={"unread": errwarn})}, expect=1,
       rule="a state before that is none: no line counts, reported")
an04 = Run(R(part_name(7)), ["--part", "7/29"], START[7] - 200, unread=errwarn)
an04.before().refuse("a command of the state could not be read: " + list(errwarn)[0] + " " + list(errwarn.values())[0])
c.case("AN04-refused-for-it", replace={7: an04.text() + full7}, expect=0, rule="1.6: a refusal")

# ---------------------------------------------------------------- AP. probes (the extras of the review of ea6c291, in form 4)
probe_cmd = "/x/python tests/mutation_part.py /x/r.txt"
c.case("AP01-only-a-cut-header", {"only-cut.txt": "2026-12-16T00:00:00Z tests/mutation_part.py, form 4, a pa"}, expect=0, rule="no line that was not cut: no run")
c.case("AP02-only-a-header", {"only-header.txt": f"2026-12-16T00:00:00Z tests/mutation_part.py, form 4, a part: {probe_cmd} -- --part 1/29\n"}, expect=0,
       rule="a run that did not start its check")
c.case("AP03-state-without-lines", {"state.txt": f"2026-12-16T00:00:00Z tests/mutation_part.py, form 4, a state alone: {probe_cmd} --state x\n2026-12-16T00:00:01Z state x\n"},
       expect=0, rule="a state alone that is none")
c.case("AP04-unsplittable-header", {"bad.txt": f"2026-12-16T00:00:00Z tests/mutation_part.py, form 4, a part: /x/python tests/mutation_part.py \"/x/r.txt -- --part 1/2\n"},
       expect=2, rule="2.8 (b): a first line whose command line cannot be split makes the file no record")
z8 = P(3).split("\n")
at3 = next(i for i, line in enumerate(z8) if "| part 3/29" in line)
z8.insert(at3, z8[at3][:21] + "| <frozen importlib._bootstrap>:241: DeprecationWarning: a warning that the check printed first")
z8[at3 + 1] = z8[at3 + 1].replace("part 3/29: entries 23 to 33", "part 3/28: entries 24 to 35")
c.case("AP05-Z08-a-warning-before-a-first-line-of-another-split", replace={3: "\n".join(z8)}, expect=0,
       rule="2.7: the first line is the first marked line before the control in the form 'part K/N: ...'; another split: report")

# ---------------------------------------------------------------- AQ. corners found by reading the script (phase 3)
c.case("AQ01-trial-directory-with-a-colon-state-after-shows-a-file",
       {"trial.txt": BN([X], "trial.txt", helper="tempdir", given="/root/tri:al/sub", after={"files": ["/root/tri:al/sub/pytest.ini"]})},
       expect=0, rule="what a trial's states show of the machine is named (a file of the eight names): its states must be read")
c.case("AQ02-part-whose-temporary-directory-has-a-colon", replace={7: P(7, before={"temporary": "/tmp/a:b", "note": "not-tmp"}, after={"temporary": "/tmp/a:b", "note": "not-tmp"})},
       expect=1, rule="a state before with a reason of the refusal (not /tmp): no line counts, reported")
bad = BN([X], special={X: {"verdict": "BROKEN", "marks": ["load"], "output": ["an output line", "2 failed"]}}).encode().replace(b"an output line", b"an output \xff line")
c.case("AQ03-invalid-utf8-in-a-line-that-was-not-cut", {"by-name-1.txt": bad}, expect=2,
       rule="2.8 (c): a line that was not cut and is not UTF-8 makes the file no record")
nb = BN([117]).replace(NAMES[116] + ": tests failed", "a name of no entry: tests failed")
nb = nb.replace(nb[nb.index("\n") + 1 : nb.index(" command: ") - 20], "", 1)
c.case("AQ04-name-the-list-lacks-in-a-run-without-a-state-before", {"by-name-1.txt": nb}, expect=1,
       rule="4.6: a name that the list lacks in a run without a state before, read as a run of the commit of the check")

# ---------------------------------------------------------------- AR. the held "this run" line written twice (the implementer's decision)
twice_held = P(7, stop_after=72, end="none")
last_this_run = [line for line in twice_held.split("\n") if " this run: " in line[:31]][-1]
c.case("AR01-held-this-run-line-twice-then-cut-off", {"by-name-1.txt": BN(rest7)},
       replace={7: twice_held + last_this_run[:20] + " " + last_this_run[21:] + "\n" + utc(START[7] + 4000) + " cut off by signal 15\n"
                + state_alone(R(part_name(7)), START[8] - 30, directories=["/tmp/tmpq3x9l2ab"])}, expect=0,
       rule="the second copy of the held line belongs to no line: 72 keeps its 'this run' line; 73 to 78 by name")
c.case("AR02-held-this-run-line-twice-then-failure", {"by-name-1.txt": BN(rest7)},
       replace={7: twice_held + last_this_run + "\n" + utc(START[7] + 4000) + " tests/mutation_part.py failed: RuntimeError('x')\n"
                + state_alone(R(part_name(7)), START[8] - 30)}, expect=0,
       rule="reported (a failure after the control); 68 to 72 count; 73 to 78 by name")

# ================================================================ new for 322bc21
# ---------------------------------------------------------------- BA. lines "tests/mutation_part.py failed" (4.2, 4.5)
FAIL_STATE = "RuntimeError('the list of the processes failed')"
ba_killed = P(7, stop_after=72, end="kill")


def failed_alone(record: str, moment: int, after_state: bool, label: str = "after the part was cut off", **defaults: object) -> str:
    """The --state form whose script failed: before its state (no state) or after it."""
    text = state_alone(record, moment, label, **defaults)
    if after_state:
        return text + utc(moment + 1) + " tests/mutation_part.py failed: " + FAIL_STATE + "\n"
    return text.split("\n", 1)[0] + "\n" + utc(moment + 1) + " tests/mutation_part.py failed: " + FAIL_STATE + "\n"


c.case("BA01-state-form-failed-before-its-state-then-a-good-one", {"by-name-1.txt": BN(rest7)},
       replace={7: ba_killed + failed_alone(R(part_name(7)), START[8] - 60, False) + state_alone(R(part_name(7)), START[8] - 30, directories=["/tmp/tmpq3x9l2ab"])},
       expect=0, rule="4.2: a failure line of the --state form is reported; it names no run that did not start; the next state alone gives the state after")
c.case("BA02-state-form-failed-after-its-state", {"by-name-1.txt": BN(rest7)},
       replace={7: ba_killed + failed_alone(R(part_name(7)), START[8] - 30, True, directories=["/tmp/tmpq3x9l2ab"])},
       expect=0, rule="4.2: reported; the state before the failure line is a state and gives the state after")
c.case("BA03-state-form-failed-and-nothing-else", {"by-name-1.txt": BN(rest7)},
       replace={7: ba_killed + failed_alone(R(part_name(7)), START[8] - 30, False)},
       expect=1, rule="4.2: reported; the part still has no state after: no line counts")
ba04 = Run(R("part-07-of-29-again.txt"), ["--part", "7/29"], LATER)
ba04.header().failed("RuntimeError('the handler cannot be set')")
ba04.state("before", "before")
c.case("BA04-failure-between-the-header-and-the-state-before", {"part-07-of-29-again.txt": ba04.text()}, expect=0,
       rule="4.2, 4.5: a changed record: the failure line before the state before is reported; the run did not start its check")
ba05 = Run(R("part-07-of-29-again.txt"), ["--part", "7/29"], LATER)
ba05.before()
cut_at = ba05.out[-1].index("python -m pip list:") + 25
ba05.out[-1] = ba05.out[-1][:cut_at] + CUT
ba05.failed("the record cannot be written: [Errno 28] No space left on device")
c.case("BA05-failure-after-a-state-before-cut-with-its-mark", {"part-07-of-29-again.txt": ba05.text()}, expect=0,
       rule="4.5: a write of the state before that failed inside a line: the next write marks it, then the failure line: reported, did not start")
ba06 = Run(R("part-07-of-29-again.txt"), ["--part", "7/29"], LATER)
ba06.before()
lines06 = ba06.out[-1].split("\n")
ba06.out[-1] = "\n".join(lines06[:5])
ba06.failed("the record cannot be written: [Errno 28] No space left on device")
c.case("BA06-failure-after-a-state-before-cut-at-a-line-end", {"part-07-of-29-again.txt": ba06.text()}, expect=0,
       rule="4.5: a state before that stopped at the end of a line (no mark): a state that is none, then the failure line: reported, did not start")
ba07 = Run(R("part-07-of-29-again.txt"), ["--part", "7/29"], LATER)
ba07.before(directories=["/tmp/tmpold"]).refuse("a directory of a check: /tmp/tmpold").failed("BrokenPipeError(32, 'Broken pipe')")
c.case("BA07-failure-after-a-refusal-line", {"part-07-of-29-again.txt": ba07.text()}, expect=0,
       rule="4.2: a failure after a refusal is reported (choice refused_failed: also named as a run that did not start)")
ba08 = Run(R("anyway.txt"), ["--part", "7/29"], LATER, anyway=True)
ba08.before(status=["?? x"]).although("the tree is not clean").failed("RuntimeError('before the command: line')")
c.case("BA08-failure-before-the-command-with-the-option", {"anyway.txt": ba08.text()}, expect=0,
       rule="4.2: a run started with the option: its failure line is not reported, nor is it named")
_ba09 = part(R(part_name(7)), 7, PARTS, START[7], control=False, end="none")
_ba09.t += 3
_ba09.line("cut off by signal 15").failed("RuntimeError('after the cut-off')")
_ba09.t += 1
_ba09.state("after the part was cut off", "after", directories=["/tmp/tmpq3x9l2ab"])
ba09 = _ba09.text()
c.case("BA09-failure-after-a-cut-off-before-the-control", replace={7: ba09}, expect=1,
       rule="a changed record: reported; cut off before its control (choice failed_after_cut) or a control that failed: 1 either way")
c.case("BA09b-the-same-and-68-to-78-by-name", {"by-name-1.txt": BN(list(range(LOW7, HIGH7 + 1)))}, replace={7: ba09}, expect=0,
       rule="as BA09, with the entries by name: 0 either way")
c.case("BA10-failure-of-a-run-with-3.8.0", {"xdist-3.8.0-1.txt": BN([117, 119], "xdist-3.8.0-1.txt", special={119: None}, end="failed-state", **ENV380)},
       expect=0, rule="4.2: a run with 3.8.0 is neither with the option nor a trial: reported")
c.case("BA11-failure-of-a-run-of-another-commit", {"old.txt": BN([X], "old.txt", start=START[1] - 9000, end="failed-state", commit=OTHER_COMMIT)},
       expect=0, rule="4.2: a run of another commit: reported")
ba12 = Run(R("by-name-1.txt"), ["no such word"], LATER)
ba12.before()
ba12.t += 1
ba12.command()
ba12.check("no entry has one of these words in its name")
ba12.line("exit code: 1").failed("RuntimeError('in the state after')")
c.case("BA12-failure-of-a-run-that-selects-no-entry", {"by-name-1.txt": ba12.text()}, expect=0,
       rule="4.2, 4.7: reported; it needs no control and gets no name for a missing one")
ba13 = P(7, stop_after=72, end="none") + utc(START[7] + 3000) + " tests/mutation_part.py failed: RuntimeError('one')\n" + utc(START[7] + 3001) + " tests/mutation_part.py failed: RuntimeError('two')\n"
c.case("BA13-two-failure-lines-in-one-run", {"by-name-1.txt": BN(rest7)}, replace={7: ba13}, expect=1,
       rule="a changed record: both lines reported; no state after: no line counts")
ba14 = P(7, stop_after=72, end="failed-state")
ba14 = ba14.replace(ba14[ba14.index("\n") + 1 : ba14.index(" command: ") - 20], "", 1)
c.case("BA14-failure-after-the-control-of-a-run-without-a-state-before", {"by-name-1.txt": BN(rest7)}, replace={7: ba14}, expect=1,
       rule="4.8: reported for its failure line and as a run without a state before; nothing else named for it; no line counts")
c.case("BA15-state-form-of-the-helper-failed", {"by-name-1.txt": BN(rest7)},
       replace={7: ba_killed + failed_alone(R(part_name(7)), START[8] - 60, False, helper="tempdir", given="/root/trial/sub")
                + state_alone(R(part_name(7)), START[8] - 30, directories=["/tmp/tmpq3x9l2ab"])},
       expect=0, rule="4.2: a state alone through the helper is a trial: not reported")
c.case("BA16-state-form-outside-tmp-failed-after-its-state", {"by-name-1.txt": BN(rest7)},
       replace={7: ba_killed + failed_alone(R(part_name(7)), START[8] - 30, True, temporary="/var/tmp", note="not-tmp")},
       expect=0, rule="4.2: reported, and the state alone outside /tmp is reported and taken")
ba17 = Run(R("part-07-of-29-again.txt"), ["--part", "7/29"], LATER)
ba17.header().failed("RuntimeError('the handler cannot be set')")
c.case("BA17-header-and-failure-of-the-part-again-then-the-part-again", {"part-07-of-29-again.txt": ba17.text() + P(7, "part-07-of-29-again.txt", LATER + 100)}, expect=0,
       rule="4.2, 4.5: reported; the run that did not start is cleared by the run of the same command line")
c.case("BA18-failure-before-the-control-of-a-part-ran-again-later", {"part-07-of-29-again.txt": P(7, "part-07-of-29-again.txt", LATER, control=False, end="failed-state"),
                                                                     "part-07-of-29-again-2.txt": P(7, "part-07-of-29-again-2.txt", LATER + 9000, control={"number": 591})},
       expect=0, rule="4.1: the failure (a control that failed) is cleared by the run again whatever its control, which is named in turn; reported (4.2)")

# ---------------------------------------------------------------- BB. a list without an entry (4.3)
EMPTY = HERE / "clones" / "emptylist"
c.case("BB01-empty-list-state-alone", {"state.txt": state_alone(R("state.txt"), LATER)}, base=False, checkout=EMPTY, expect=2, rule="4.3")
bb02 = Run(R("refused.txt"), ["--part", "1/29"], LATER)
bb02.before(directories=["/tmp/tmpold"]).refuse("a directory of a check: /tmp/tmpold")
c.case("BB02-empty-list-refused-start", {"refused.txt": bb02.text()}, base=False, checkout=EMPTY, expect=2, rule="4.3")
c.case("BB03-empty-list-a-part", {"part-01-of-29.txt": P(1)}, base=False, checkout=EMPTY, expect=2, rule="4.3")
c.case("BB04-empty-list-an-empty-file", {"empty.txt": ""}, base=False, checkout=EMPTY, expect=2, rule="4.3")
c.case("BB05-empty-list-words-that-select-nothing", {"by-name-1.txt": ba12.text()}, base=False, checkout=EMPTY, expect=2, rule="4.3")
c.case("BB06-empty-list-after-the-main", {"state.txt": state_alone(R("state.txt"), LATER)}, base=False, checkout=HERE / "clones" / "emptylist2", expect=2, rule="4.3")

# ---------------------------------------------------------------- BC. the key df -h DIR: read whole (2.6)
c.case("BC01-state-alone-in-a-directory-with-a-colon-as-the-state-after", {"by-name-1.txt": BN(rest7)},
       replace={7: killed7 + state_alone(R(part_name(7)), START[8] - 30, temporary="/var/t:mp", note="not-tmp")},
       expect=0, rule="2.6: taken all the same, named with a report")
c.case("BC02-trial-in-a-directory-with-colon-space", {"trial.txt": BN([X], "trial.txt", helper="tempdir", given="/root/x: y/sub", after={"files": ["/root/x: y/sub/pytest.ini"]})},
       expect=0, rule="2.6: the states of the trial read; the file is named")
c.case("BC03-trial-in-a-directory-whose-name-ends-with-a-colon", {"trial.txt": BN([X], "trial.txt", helper="tempdir", given="/root/x:/sub", after={"files": ["/root/x:/pytest.ini"]})},
       expect=0, rule="2.6: the states of the trial read; the file is named")
c.case("BC04-trial-in-a-directory-whose-name-holds-the-note-of-elsewhere", {"trial.txt": BN([X], "trial.txt", helper="tempdir", given="/root/x (not /tmp)/sub", after={"files": ["/root/x (not /tmp)/pytest.ini"]})},
       expect=0, rule="2.6: one note is taken off: the given note; the rest is the directory")
c.case("BC05-state-alone-in-a-directory-whose-name-holds-a-note", {"by-name-1.txt": BN(rest7)},
       replace={7: killed7 + state_alone(R(part_name(7)), START[8] - 30, temporary="/var/x (not /tmp)", note="not-tmp")},
       expect=0, rule="2.6: the note of a state alone taken off once")
c.case("BC06-part-in-a-directory-with-a-colon-and-its-df-not-read", replace={7: P(7, before={"temporary": "/tmp/a:b", "note": "not-tmp", "unread": {"df -h /tmp/a:b:": "`df -h /tmp/a:b` was ended by signal 9"}})},
       expect=1, rule="a state before with an answer not read is none: no line counts, reported")
c.case("BC07-part-in-tmp-colon", replace={7: P(7, before={"temporary": "/tmp:x", "note": "not-tmp"}, after={"temporary": "/tmp:x", "note": "not-tmp"})},
       expect=1, rule="2.6: the state before reads and shows a reason of the refusal: no line counts, reported")
c.case("BC08-trial-in-tmp-given", {"trial.txt": BN([X], "trial.txt", helper="tempdir", given="/tmp", after={"files": ["/tmp/pytest.ini"]})},
       expect=0, rule="2.6: the given note after /tmp itself")

# ---------------------------------------------------------------- BD. a first line that cannot be read as a command line (2.8 (b), widened)
H = "2026-12-16T00:00:00Z tests/mutation_part.py, form 4, "
c.case("BD01-helper-with-two-words", {"bad.txt": H + "a part: /x/python docs/design/part_trials.py\n"}, expect=2,
       rule="the implementer's widening: fewer than three words: no record (choice header_short)")
c.case("BD02-one-word", {"bad.txt": H + "a part: /x/python\n"}, expect=2, rule="no command line of the script")
c.case("BD03-empty-python-three-words", {"ok.txt": H + "a part: '' tests/mutation_part.py /x/r.txt -- --part 1/29\n"}, expect=0,
       rule="three words, the first empty (sys.executable can be empty): a run that did not start its check")
c.case("BD04-state-alone-with-two-words", {"bad.txt": H + "a state alone: /x/python tests/mutation_part.py\n"}, expect=2, rule="no command line of the script")
c.case("BD05-helper-with-three-words", {"ok.txt": H + "a part: /x/python docs/design/part_trials.py part\n"}, expect=0,
       rule="three words: a trial that did not start its check")
c.case("BD06-a-later-run-whose-first-line-has-two-words", replace={7: P(7) + utc(START[8] - 30) + " tests/mutation_part.py, form 4, a part: /x/python docs/design/part_trials.py\n"},
       expect=2, rule="the widening applies to every first line of a run")
c.case("BD07-no-words", {"bad.txt": H + "a part: \n"}, expect=2, rule="no command line of the script")

# ---------------------------------------------------------------- BE. a "," in the path of a file of the eight names (2.8 (f))
c.case("BE01-trial-in-a-directory-with-a-comma-sample-and-this-run", {"trial.txt": BN([X], "trial.txt", helper="tempdir", given="/root/a,b/sub",
       special={X: {"marks": ["file"], "files": ["/root/a,b/pytest.ini"], "sample_files": ["/root/a,b/pytest.ini"]}})},
       expect=0, rule="2.8 (f): the sample and the 'this run' line read; the file is named")
c.case("BE02-two-files-one-with-a-comma", {"trial.txt": BN([X], "trial.txt", helper="tempdir", given="/root/a,b/sub",
       special={X: {"marks": ["file"], "files": ["/root/a,b/pytest.ini", "/root/tox.ini"], "sample_files": ["/root/a,b/pytest.ini", "/root/tox.ini"]}})},
       expect=0, rule="2.8 (f): two files, one with a comma")
c.case("BE03-a-comma-in-a-state-after", {"trial.txt": BN([X], "trial.txt", helper="tempdir", given="/root/a,b/sub", after={"files": ["/root/a,b/pytest.ini"]})},
       expect=0, rule="the files of a state are separated by ', ' as well")
c.case("BE04-a-comma-and-a-space-in-a-path", {"trial.txt": BN([X], "trial.txt", helper="tempdir", given="/root/a, b/sub",
       special={X: {"marks": ["file"], "files": ["/root/a, b/pytest.ini"], "sample_files": ["/root/a, b/pytest.ini"]}})},
       expect=None, rule="2.8 (f): read as its pieces or no record (the implementer's reading)")
c.case("BE05-part-sample-shows-a-file-with-a-comma", {"by-name-1.txt": BN([X], special={X: {"marks": ["file"], "files": ["/tmp/a,b/pytest.ini"], "sample_files": ["/tmp/a,b/pytest.ini"]}})},
       expect=1, rule="a changed record: the line is marked for a file: run again")

# ---------------------------------------------------------------- BF. AE02 the other way: the twin first (2.5)
twin1 = P(KX, special={X: {"failed": 1, "listed": OTHERS[:1]}})
c.case("BF01-full-tie-twin-first-named-a", {"a-twin.txt": twin1}, replace={KX: part24}, expect=1,
       rule="2.5: the twin's lines come first; part 24's line meets the rule second: sent back, no later line: named")
c.case("BF02-full-tie-twin-first-named-z", {"z-twin.txt": twin1}, replace={KX: part24}, expect=1,
       rule="2.5: the same records, the twin renamed: the name decides nothing")
c.case("BF03-full-tie-twin-first-given-first", {"a-twin.txt": twin1}, replace={KX: part24}, order="files-first", expect=1,
       rule="2.5: the order in which the records are given decides nothing")

# ---------------------------------------------------------------- BH. a run without a state before (4.8)
def no_before(text: str) -> str:
    return text.replace(text[text.index("\n") + 1 : text.index(" command: ") - 20], "", 1)


c.case("BH01-no-state-before-state-after-shows-a-process", replace={7: no_before(P(7, after={"processes": ["4242 /x/python tests/mutation_check.py --part 7/29"]}))},
       expect=1, rule="4.8: what its state after shows is named as for any run (a process of a check: a report)")
c.case("BH02-no-state-before-no-state-after", replace={7: no_before(P(7, end="kill"))},
       expect=1, rule="4.8: the missing state after is not named")
c.case("BH03-no-state-before-first-line-of-another-split", replace={7: no_before(P(7, first="part 7/28: entries 70 to 81 of the 326 selected"))},
       expect=1, rule="4.8: nothing more named (not the first line of another split)")
c.case("BH04-no-state-before-state-after-shows-a-file", replace={7: no_before(P(7, after={"files": ["/tmp/tox.ini"]}))},
       expect=1, rule="4.8: the file that its state after shows is named")
c.case("BH05-no-state-before-control-failed", replace={7: no_before(P(7, control={"failed": True}))},
       expect=1, rule="4.8: its control that failed is not named")

c.case("BH06-no-state-before-last-part-state-after-shows-a-file", replace={29: no_before(P(29, after={"files": ["/tmp/pytest.ini"]}))},
       expect=1, rule="4.8: the file that its state after shows is named (no later state before clears it)")
c.case("BH07-no-state-before-last-part-state-after-shows-a-directory", replace={29: no_before(P(29, after={"directories": ["/tmp/tmpzz9"]}))},
       expect=1, rule="4.8: the directory of a check that its state after shows is named")
c.case("BH08-no-state-before-then-a-state-alone", replace={29: no_before(P(29)) + state_alone(R(part_name(29)), END + 300, files=["/tmp/tox.ini"])},
       expect=1, rule="4.8: the state alone after a run that has its own state after is a state alone (its file is named)")

# ---------------------------------------------------------------- BJ. probes of phase 3
c.case("BJ01-three-words-but-not-the-script", {"other.txt": H + "a part: /x/python /x/other.py /x/r.txt -- --part 1/29\n"}, expect=None,
       rule="plan line 223: three words (the Python, the script and RECORD); the script counts them only (the reader: no record)")
bj02_again = part(R("part-07-of-29-again.txt"), 7, PARTS, LATER, control=False, end="failed-state").text()
c.case("BJ02-control-failed-then-the-part-again-failed-before-its-control", {"part-07-of-29-again.txt": bj02_again}, replace={7: P(7, control={"failed": True})},
       expect=1, rule="4.1: the run again clears the first control whatever it shows; its own failure (before its control) is named in turn and reported")
bj03 = state_alone(R(part_name(7)), START[8] - 30, directories=["/tmp/tmpq3x9l2ab"])
bj03_head, bj03_rest = bj03.split("\n", 1)
c.case("BJ03-state-form-failure-line-before-its-state", {"by-name-1.txt": BN(rest7)},
       replace={7: ba_killed + bj03_head + "\n" + utc(START[8] - 30) + " tests/mutation_part.py failed: RuntimeError('x')\n" + bj03_rest},
       expect=0, rule="a changed record: the failure line is reported; the state that follows is read and gives the state after")
c.case("BJ04-failure-line-in-a-state-alone-given-twice", {"alone.txt": failed_alone(R("alone.txt"), LATER, True), "alone-copy.txt": failed_alone(R("alone.txt"), LATER, True)},
       expect=0, rule="a state alone at two places is two runs (plan line 229); each failure line is reported")

if __name__ == "__main__":
    print(f"{len(c.made)} cases written below {CASES}")
