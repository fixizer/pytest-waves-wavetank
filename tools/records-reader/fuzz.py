#!/usr/bin/env python3
"""Random combinations for the differential test: python -B fuzz.py FIRST_SEED COUNT [--keep].

Each seed makes one scenario around one or two entries: their lines in their parts and in up to three later (or
earlier) runs by name, with random verdicts, marks, missing "this run" lines, controls, ends of the run, states
after, versions, commits and --start-anyway.  The script and the reader, set to the readings that the script is
known to take (reader.SCRIPT_PROFILE), have to agree on the exit code, on which lines count, on the entries to run
again and on the tally; a seed where they do not is kept below fuzz/ and printed.
"""
from __future__ import annotations

import random
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import diff  # noqa: E402
import reader  # noqa: E402
from gen import (  # noqa: E402
    COUNT, END, ENV_380, FIVE, OTHER_COMMIT, OTHERS, PARTS, PIP_380, PIP_MORE, REPO, START, TESTS, Cases, bounds, by_name,
    holder, part, part_name, record_path, state_alone,
)

FUZZ = HERE / "fuzz"


def pick(rng: random.Random, weighted: list[tuple[object, float]]) -> object:
    total = sum(weight for _value, weight in weighted)
    at = rng.random() * total
    for value, weight in weighted:
        at -= weight
        if at <= 0:
            return value
    return weighted[-1][0]


def entry_spec(rng: random.Random) -> dict | None:
    verdict = pick(rng, [("killed", 40), ("two", 15), ("five", 5), ("SURVIVED", 20), ("BROKEN", 9), ("STALE", 3), ("none-listed", 2), (None, 5)])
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
    """The options of a run and how it ends: finish, kill, kill+state, cut, cut-no-state+state."""
    options: dict = {}
    control = pick(rng, [(None, 80), ({"number": 591}, 9), ({"failed": True}, 4), ({"marks": ["file"]}, 4), ({"this_run": False}, 3)])
    if control:
        options["control"] = control
    end = pick(rng, [("finish", 68), ("differs", 5), ("dirty", 3), ("kill", 7), ("kill+state", 7), ("cut", 6), ("cut-no-state+state", 4)])
    env = pick(rng, [(None, 84), ("380", 7), ("more", 4), ("version", 2), ("commit", 3)])
    if env == "380":
        options.update(python=ENV_380, pip=PIP_380)
    elif env == "more":
        options["pip"] = PIP_MORE
    elif env == "version":
        options["version"] = "3.15.3"
    elif env == "commit":
        options["commit"] = OTHER_COMMIT
    if rng.random() < 0.06:
        options["anyway"] = True
    return options, str(end)


def finish(text_of: object, options: dict, end: str, record: str, moment: int) -> str:
    """Build the run with its end; ``text_of`` takes the keyword arguments of part() or by_name()."""
    kw = dict(options)
    if end == "differs":
        kw["after"] = {"commit": OTHER_COMMIT if kw.get("commit") != OTHER_COMMIT else "0" * 64}
    elif end == "dirty":
        kw["after"] = {"status": [" M src/pytest_waves/plugin.py"]}
    elif end in ("kill", "kill+state"):
        kw["end"] = "kill"
    elif end == "cut":
        kw["end"] = "cut"
    elif end == "cut-no-state+state":
        kw["end"] = "cut-no-state"
    run = text_of(**kw)  # type: ignore[operator]
    text = run.text()
    if end in ("kill+state", "cut-no-state+state"):
        defaults = {key: value for key, value in options.items() if key in ("python", "pip", "version", "commit")}
        text += state_alone(record, run.end + 20, directories=["/tmp/tmpq3x9l2ab"], **defaults)
    return text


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
        replace[k] = finish(lambda **kw: part(record, k, PARTS, START[k], special=special, **kw), options, end, record, START[k])
        if rng.random() < 0.12:  # the part ran again
            options, end = run_options(rng)
            again = record_path(f"part-{k:02d}-of-{PARTS}-again.txt")
            special2 = {target: entry_spec(rng) for target in special}
            files[f"part-{k:02d}-of-{PARTS}-again.txt"] = finish(
                lambda **kw: part(again, k, PARTS, END + 100000, special=special2, **kw), options, end, again, 0)
    moment = END + 600
    for index in range(rng.choice([0, 1, 1, 2, 2, 3])):
        numbers = sorted(rng.sample(targets, k=rng.randint(1, len(targets))))
        special = {number: entry_spec(rng) for number in numbers}
        options, end = run_options(rng)
        name = f"by-name-{index + 1}.txt"
        record = record_path(name)
        start = moment if rng.random() > 0.1 else START[1] - 9000 * (index + 1)
        files[name] = finish(lambda **kw: by_name(record, numbers, start, special=special, **kw), options, end, record, start)
        moment += 9000
    name = f"seed-{seed:05d}"
    cases.case(name, files, replace=replace, expect=None, rule="random", order=rng.choice(["base-first", "files-first", "reversed"]))
    return name


def main(argv: list[str]) -> int:
    first, count = int(argv[1]), int(argv[2])
    keep = "--keep" in argv
    cases = Cases(FUZZ)
    different = 0
    for seed in range(first, first + count):
        name = scenario(seed, cases)
        case = __import__("json").loads((FUZZ / name / "case.json").read_text())
        code, output, error = diff.run_script(Path(case["checkout"]), str(case["tests"]), case["records"])
        script = diff.read_script(code, output, error)
        mine, _result = diff.read_reader(Path(case["checkout"]), int(case["tests"]), case["records"], dict(reader.SCRIPT_PROFILE))
        differences = [
            difference for difference in diff.compare(script, mine)
            if not difference.startswith(("WITH A REPORT", "WITHOUT ONE"))  # the lists of what is to be dealt with
        ]
        if differences:
            different += 1
            print(f"DIFF  {name}: script {script['exit']}, reader {mine['exit']}")
            for difference in differences[:6]:
                print("      " + difference[:600])
        elif not keep:
            shutil.rmtree(FUZZ / name)
    print(f"{count} seeds from {first}: {different} with a difference")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
