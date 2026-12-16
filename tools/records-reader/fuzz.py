#!/usr/bin/env python3
"""Random combinations for the differential test of e8d91e0: python -B fuzz.py FIRST_SEED COUNT [--keep] [--default].

Each seed makes one scenario around one or two entries: their lines in their parts and in up to three later (or
earlier) runs by name, with random verdicts (killed, two or five of the five tests, none listed, SURVIVED, BROKEN,
STALE, no line), marks, missing "this run" lines, controls, ends of the run (a normal end, a state after that
differs or is not clean or has an answer that was not read, a kill, a cut-off with or without its state, a failure
of the script, a record that filled inside the "this run" line of the entry and was marked by the --state form),
states alone in between (one that is none, a command line alone, a refused start, one written through the helper,
one outside /tmp), versions, commits, --start-anyway and trials; and, new for e8d91e0, a failure of the script before
or after the control or after the check ended (with or without its state), a part cut off or ended before its
control, a late signal line, runs of the helper's part, inject and deadlock, runs by name with 3.8.0 cut off, and
copies of a record cut at any byte.  The script and the reader, set to the readings
that the script was found to take (reader.SCRIPT_PROFILE, or the reader's own with --default), have to agree on
the exit code, on which lines count, on the entries to run again and on the tally; a seed where they do not is
kept below fuzz/ and printed.
"""
from __future__ import annotations

import json
import os
import random
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import diff  # noqa: E402
import reader  # noqa: E402
from gen import (  # noqa: E402
    COUNT, CUT, END, ENV_380, FIVE, OTHER_COMMIT, PARTS, PIP_380, PIP_MORE, START, Cases, Run, bounds, by_name,
    holder, part, part_name, record_path, state_alone, utc,
)

FUZZ = HERE / os.environ.get("FUZZDIR", "fuzz")
UNREAD = {"python -m pip list:": "`python -m pip list` was ended by signal 15"}


def pick(rng: random.Random, weighted: list[tuple[object, float]]) -> object:
    total = sum(weight for _value, weight in weighted)
    at = rng.random() * total
    for value, weight in weighted:
        at -= weight
        if at <= 0:
            return value
    return weighted[-1][0]


def entry_spec(rng: random.Random) -> dict | None:
    verdict = pick(rng, [("killed", 40), ("two", 14), ("five", 4), ("SURVIVED", 18), ("BROKEN", 8), ("STALE", 5), ("none-listed", 4), (None, 7)])
    if verdict is None:
        return None
    spec: dict = {
        "killed": {}, "two": {"failed": 2, "listed": FIVE[2:4]}, "five": {"failed": 5, "listed": FIVE[:4]},
        "SURVIVED": {"verdict": "SURVIVED"}, "BROKEN": {"verdict": "BROKEN"}, "STALE": {"verdict": "STALE"},
        "none-listed": {"failed": 2, "listed": []},
    }[verdict]  # type: ignore[index]
    spec = dict(spec)
    marks = pick(rng, [((), 60), (("load",), 12), (("file",), 10), (("gap",), 5), (("load", "file"), 5), (("stall",), 4), (("space",), 4)])
    if marks:
        spec["marks"] = list(marks)  # type: ignore[arg-type]
    if rng.random() < 0.12:
        spec["this_run"] = False
        if rng.random() < 0.4:
            spec[rng.choice(["sample_files", "line_files"])] = ["/tmp/tox.ini"]
    return spec


def run_options(rng: random.Random) -> tuple[dict, str]:
    """The options of a run and how it ends."""
    options: dict = {}
    control = pick(rng, [(None, 80), ({"number": 591}, 8), ({"failed": True}, 4), ({"marks": ["file"]}, 4), ({"this_run": False}, 3), ({"number": "?"}, 1)])
    if control:
        options["control"] = control
    end = pick(rng, [
        ("finish", 60), ("differs", 4), ("dirty", 3), ("unread-after", 2), ("kill", 6), ("kill+state", 7), ("cut", 6),
        ("cut-no-state+state", 3), ("failed", 2), ("failed+state", 3), ("kill+between+state", 3), ("kill+helper-state", 1),
        ("kill+elsewhere-state", 1), ("kill+run+state", 1),
        ("failed-state", 4), ("failed-before", 3), ("cut-before", 4), ("kill-before+state", 2), ("exit2-before", 2),
        ("late", 3), ("q2", 2), ("q2+state", 1), ("after-exit-failed-state", 2),
    ])
    env = pick(rng, [(None, 82), ("380", 7), ("more", 4), ("version", 2), ("commit", 3), ("trial", 2), ("inject", 1), ("hpart", 1), ("deadlock", 1)])
    if env == "380":
        options.update(python=ENV_380, pip=PIP_380)
    elif env == "more":
        options["pip"] = PIP_MORE
    elif env == "version":
        options["version"] = "3.15.3"
    elif env == "commit":
        options["commit"] = OTHER_COMMIT
    elif env == "trial":
        options.update(helper="tempdir", given="/root/trial/sub")
    elif env == "inject":
        options.update(helper="inject:" + rng.choice(["reader", "betweenloop", "stateafter"]))
    elif env == "hpart":
        options.update(helper="part")
    elif env == "deadlock":
        options.update(helper="deadlock")
    if rng.random() < 0.06:
        options["anyway"] = True
    if rng.random() < 0.03:
        options["before"] = {"status": ["?? notes.txt"]}
    return options, str(end)


def finish(rng: random.Random, text_of: object, options: dict, end: str, record: str) -> str:
    """Build the run with its end; ``text_of`` takes the keyword arguments of part() or by_name()."""
    kw = dict(options)
    if end == "differs":
        kw["after"] = {"commit": OTHER_COMMIT if kw.get("commit") != OTHER_COMMIT else "0" * 64}
    elif end == "dirty":
        kw["after"] = {"status": [" M src/pytest_waves/plugin.py"]}
    elif end == "unread-after":
        kw["after"] = {"unread": UNREAD}
    elif end.startswith("kill"):
        kw["end"] = "kill"
    elif end == "cut":
        kw["end"] = "cut"
    elif end == "cut-no-state+state":
        kw["end"] = "cut-no-state"
    elif end == "failed-state":
        kw["end"] = "failed-state"
    elif end == "failed-before":
        kw["end"], kw["control"] = "failed-state", False
    elif end == "cut-before":
        kw["end"], kw["control"] = "cut", False
    elif end == "kill-before+state":
        kw["end"], kw["control"] = "kill", False
    elif end == "exit2-before":
        kw["end"], kw["control"] = "exit2", False
    elif end in ("q2", "q2+state"):
        kw["end"], kw["control"] = "none", False
    elif end in ("late", "after-exit-failed-state"):
        kw["end"] = "none"
    elif end.startswith("failed"):
        kw["end"] = "failed"
    run = text_of(**kw)  # type: ignore[operator]
    if end == "late":
        run.check(", ".join(f"{run.entries.count(v)} {v}" for v in ("killed", "SURVIVED", "STALE", "BROKEN")))
        run.line(f"exit code: {0 if all(v == 'killed' for v in run.entries) else 1}")
        run.t += 1
        run.state("after", "after")
        run.late(rng.choice([1, 2, 15]))
    elif end == "after-exit-failed-state":
        run.check(", ".join(f"{run.entries.count(v)} {v}" for v in ("killed", "SURVIVED", "STALE", "BROKEN")))
        run.line(f"exit code: {0 if all(v == 'killed' for v in run.entries) else 1}")
        if rng.random() < 0.5:
            run.failed_state("RuntimeError('after the exit code')")
        else:
            run.failed("RuntimeError('in the state after')")
    elif end in ("q2", "q2+state"):
        run.line("exit code: 2").line("the check ended otherwise, with exit code 2: tests/mutation_part.py exits with 4")
        run.failed("RuntimeError('in the state after')")
    text = run.text()
    defaults = {key: value for key, value in options.items() if key in ("python", "pip", "version", "commit", "helper", "given")}
    later = run.end + 20
    if end == "kill+between+state":
        what = rng.choice(["none", "header", "refused"])
        if what == "none":
            text += state_alone(record, later, unread=UNREAD, **defaults)
        elif what == "header":
            text += state_alone(record, later, **defaults).split("\n", 1)[0] + "\n"
        else:
            refused = Run(record, ["--part", "1/29"], later)
            refused.before(directories=["/tmp/tmpold"]).refuse("a directory of a check: /tmp/tmpold")
            text += refused.text()
        later += 10
    if end == "kill+helper-state":
        text += state_alone(record, later, helper="tempdir", given="/root/trial/sub", **{k: v for k, v in defaults.items() if k not in ("helper", "given")})
        later += 10
    if end == "kill+elsewhere-state":
        text += state_alone(record, later, temporary="/var/tmp", note="not-tmp", **defaults)
        later += 10
    if end == "kill+run+state":
        text += by_name(record, [1], later).text()
        later += 1000
    if end in ("kill+state", "cut-no-state+state", "failed+state", "kill+between+state", "kill+helper-state", "kill+run+state",
               "kill-before+state", "q2+state"):
        text += state_alone(record, later, directories=["/tmp/tmpq3x9l2ab"], **defaults)
    return text


def cut_inside(rng: random.Random, text: str, record: str, defaults: dict) -> str:
    """The record filled inside a line of the check or a "this run" line, and the --state form marked it."""
    lines = text.split("\n")
    candidates = [index for index, line in enumerate(lines) if (" this run: " in line[:31] or " | " in line[:23]) and index > 2]
    if not candidates:
        return text
    index = rng.choice(candidates)
    keep = rng.randint(5, max(6, len(lines[index]) - 1))
    head = "\n".join(lines[:index]) + "\n" + lines[index][:keep]
    moment = (START[PARTS] + 100000)
    return head + CUT + "\n" + state_alone(record, moment, directories=["/tmp/tmpq3x9l2ab"], **defaults)


def scenario(seed: int, cases: Cases) -> str:
    rng = random.Random(seed)
    targets = rng.sample(range(1, COUNT + 1), k=rng.choice([1, 1, 2]))
    replace: dict[int, str] = {}
    files: dict[str, str] = {}
    by_part: dict[int, dict] = {}
    for target in targets:
        by_part.setdefault(holder(target), {})[target] = entry_spec(rng)
    for k, special in by_part.items():
        options, end = run_options(rng)
        if rng.random() < 0.1:
            options["stop_after"] = rng.randint(*bounds(k, PARTS))
        record = record_path(part_name(k))
        text = finish(rng, lambda **kw: part(record, k, PARTS, START[k], special=special, **kw), options, end, record)
        if rng.random() < 0.06:
            defaults = {key: value for key, value in options.items() if key in ("python", "pip", "version", "commit")}
            text = cut_inside(rng, text, record, defaults)
        replace[k] = text
        if rng.random() < 0.12:  # the part ran again
            options, end = run_options(rng)
            again = record_path(f"part-{k:02d}-of-{PARTS}-again.txt")
            special2 = {target: entry_spec(rng) for target in special}
            files[f"part-{k:02d}-of-{PARTS}-again.txt"] = finish(
                rng, lambda **kw: part(again, k, PARTS, END + 100000, special=special2, **kw), options, end, again)
    moment = END + 600
    for index in range(rng.choice([0, 1, 1, 2, 2, 3])):
        numbers = sorted(rng.sample(targets, k=rng.randint(1, len(targets))))
        special = {number: entry_spec(rng) for number in numbers}
        options, end = run_options(rng)
        name = f"by-name-{index + 1}.txt"
        record = record_path(name)
        start = moment if rng.random() > 0.1 else START[1] - 9000 * (index + 1)
        files[name] = finish(rng, lambda **kw: by_name(record, numbers, start, special=special, **kw), options, end, record)
        moment += 9000
    if rng.random() < 0.06:  # the entries of the versions with 3.8.0, perhaps cut off, perhaps run again
        record = record_path("xdist-3.8.0-1.txt")
        cut_end = rng.choice(["cut", "cut-before", "finish", "kill+state"])
        options = {"python": ENV_380, "pip": PIP_380}
        files["xdist-3.8.0-1.txt"] = finish(rng, lambda **kw: by_name(record, [117, 119], moment, **kw), options, cut_end, record)
        if rng.random() < 0.5:
            record2 = record_path("xdist-3.8.0-2.txt")
            files["xdist-3.8.0-2.txt"] = finish(rng, lambda **kw: by_name(record2, [117, 119], moment + rng.choice([-30000, 9000]), **kw),
                                                dict(options), rng.choice(["finish", "cut"]), record2)
    if rng.random() < 0.05 and (files or replace):  # a copy of a record, cut at any byte
        source = rng.choice(sorted(files) + [part_name(k) for k in replace])
        text = files.get(source) or replace[int(source[5:7])]
        data = text.encode()
        files["copy-" + source] = data[: rng.randint(1, len(data))].decode("utf-8", "replace") if False else data[: rng.randint(1, len(data))]
    name = f"seed-{seed:05d}"
    cases.case(name, files, replace=replace, expect=None, rule="random", order=rng.choice(["base-first", "files-first", "reversed"]))
    return name


def main(argv: list[str]) -> int:
    first, count = int(argv[1]), int(argv[2])
    keep = "--keep" in argv
    profile = {} if "--default" in argv else dict(reader.SCRIPT_PROFILE)
    cases = Cases(FUZZ)
    different = 0
    for seed in range(first, first + count):
        name = scenario(seed, cases)
        case = json.loads((FUZZ / name / "case.json").read_text())
        code, output, error = diff.run_script(Path(case["checkout"]), str(case["tests"]), case["records"])
        script = diff.read_script(code, output, error)
        mine, _result = diff.read_reader(Path(case["checkout"]), int(case["tests"]), case["records"], profile)
        differences = diff.compare(script, mine)
        if differences:
            different += 1
            print(f"DIFF  {name}: script {script['exit']}, reader {mine['exit']}", flush=True)
            for difference in differences[:6]:
                print("      " + difference[:600], flush=True)
        elif not keep:
            shutil.rmtree(FUZZ / name)
    print(f"{count} seeds from {first}: {different} with a difference", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
