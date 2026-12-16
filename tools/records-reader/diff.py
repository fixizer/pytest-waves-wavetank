#!/usr/bin/env python3
"""Differential test: tests/mutation_records.py of a checkout (e8d91e0) against the reviewer's reader.py.

    python -B diff.py [--show] [--lists] [--choice KEY=VALUE ...] CHECKOUT TESTS RECORD ...
    python -B diff.py --cases DIRECTORY [NAME ...]      every case of a directory made by gen.py

For one set of records it runs the script as its docstring says, in CHECKOUT, and the reader on the same
records, and compares: the exit code; for each line of an entry whether it counts; the entries named to run
again; the tally of the verdicts and of the entries reported.  With --lists it compares the numbers of the things
to be dealt with as well (their granularity differs, so they are not compared by default).  A traceback of the
script is a difference in every case.
"""
from __future__ import annotations

import ast
import json
import os
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import reader  # noqa: E402

PYTHON = "$SP/x39/venv/bin/python"
LITERAL = r"""('(?:[^'\\]|\\.)*'|"(?:[^"\\]|\\.)*")"""
LINE = re.compile(
    r"    (\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ) (killed|SURVIVED|STALE|BROKEN) " + LITERAL + r"(.*?): (counts|does not count.*)$"
)
AGAIN = re.compile(r"\s+(\d+) " + LITERAL + r": (.*)$")
TALLY = re.compile(r"verdicts: (.*?); reported without a verdict: (\d+); without a line that counts: (\d+)")


def run_script(checkout: Path, tests: str, records: list[str], extra: list[str] | None = None, env: dict | None = None) -> tuple[int, str, str]:
    command = [PYTHON, "-B", "tests/mutation_records.py", *(extra if extra is not None else ["--tests", tests]), *records]
    environment = {**os.environ, **(env or {})}
    done = subprocess.run(command, cwd=checkout, capture_output=True, text=True, timeout=600, env=environment)
    return done.returncode, done.stdout, done.stderr


def sections(output: str) -> dict[str, list[str]]:
    found: dict[str, list[str]] = {"": []}
    current = ""
    for line in output.splitlines():
        if line and not line.startswith(" ") and line.split(" ")[0].isupper() and line[:2].isupper():
            current = line
            found[current] = []
        else:
            found[current].append(line)
    return found


def part(found: dict[str, list[str]], start: str) -> list[str]:
    for title, lines in found.items():
        if title.startswith(start):
            return lines
    return []


def read_script(code: int, output: str, error: str) -> dict:
    found = sections(output)
    lines = []
    for line in part(found, "THE RUNS"):
        match = LINE.match(line)
        if match:
            lines.append((match[1], match[2], ast.literal_eval(match[3]), match[5] == "counts", match[5]))
    again: dict[str, list[str]] = {}
    for line in part(found, "TO RUN AGAIN BY NAME"):
        match = AGAIN.match(line)
        if match:
            again.setdefault(ast.literal_eval(match[2]), []).append(match[3])
    dealt = part(found, "TO BE DEALT WITH")
    with_report: list[str] = []
    without: list[str] = []
    where = None
    for line in dealt:
        if line.strip() == "with a report to the user:":
            where = with_report
        elif line.strip() == "without one:":
            where = without
        elif line.strip() and line.strip() != "none" and where is not None:
            where.append(line.strip())
    over = part(found, "OVER ALL RECORDS")
    tally_line = next((line.strip() for line in over if line.strip().startswith("verdicts:")), "")
    tally: dict[str, int] = {}
    match = TALLY.match(tally_line)
    if match:
        for piece in match[1].split(", "):
            if piece and piece != "none":
                number, _, verdict = piece.partition(" ")
                if number.isdigit():
                    tally[verdict] = int(number)
        tally["reported"] = int(match[2])
        tally["no line"] = int(match[3])
    printed = re.findall(r"^exit code (\d+)", output, flags=re.M)
    return {
        "exit": code,
        "printed_exit": int(printed[-1]) if printed else None,
        "traceback": "Traceback (most recent call last)" in error or "Traceback (most recent call last)" in output,
        "stderr": error.strip(),
        "lines": lines,
        "again": again,
        "with_report": with_report,
        "without_report": without,
        "over": [line.strip() for line in over if line.strip()],
        "tally": tally,
        "first": output.strip().splitlines()[:1],
        "output": output,
    }


def read_reader(checkout: Path, tests: int, records: list[str], choices: dict[str, str], env: dict | None = None) -> tuple[dict, reader.Result]:
    saved = dict(os.environ)
    os.environ.update(env or {})
    try:
        result = reader.judge(records, checkout, tests, choices)
    finally:
        os.environ.clear()
        os.environ.update(saved)
    summary = reader.summary(result)
    lines = []
    for run in result.runs:
        for line in run.lines:
            lines.append((line.stamp, line.verdict, line.name, not line.reasons, "; ".join(line.reasons)))
    names = result.names
    tally: dict[str, int] = {}
    for name in names:
        verdict = result.verdicts.get(name)
        if verdict is not None and name not in result.reported:
            tally[verdict] = tally.get(verdict, 0) + 1
    tally["reported"] = len(result.reported)
    tally["no line"] = sum(1 for name in names if result.verdicts.get(name) is None and name not in result.reported)
    summary["lines"] = lines
    summary["tally2"] = tally
    return summary, result


def compare(script: dict, mine: dict, lists: bool = False) -> list[str]:
    differences = []
    if script["traceback"]:
        differences.append("CRASH: the script ended with a traceback: " + (script["stderr"].splitlines() or ["?"])[-1][:200])
    if script["exit"] != mine["exit"]:
        differences.append(f"EXIT: script {script['exit']}, reader {mine['exit']}" + (f" ({mine['error']})" if mine["error"] else ""))
    if script["printed_exit"] is not None and script["printed_exit"] != script["exit"]:
        differences.append(f"the script prints exit code {script['printed_exit']} and ends with {script['exit']}")
    if script["exit"] == 2 or mine["exit"] == 2:
        return differences
    def keyed(lines: list) -> tuple[dict, dict]:
        counts_of: dict = {}
        why_of: dict = {}
        for stamp, verdict, name, counts, why in lines:
            key = (stamp, verdict, name)
            index = 0
            while (*key, index) in counts_of:
                index += 1
            counts_of[(*key, index)] = counts
            why_of[(*key, index)] = why
        return counts_of, why_of

    theirs, why_theirs = keyed(script["lines"])
    ours, why_ours = keyed(mine["lines"])
    # The script says of a line whose name the list lacks that it does not count; the reader leaves such lines alone.
    for key in list(theirs):
        if why_theirs[key] == "does not count: a name that the list lacks" and ours.get(key) is True:
            ours[key] = False
            why_ours[key] = "does not count: a name that the list lacks"
    for key in sorted(set(theirs) | set(ours)):
        if key not in theirs:
            differences.append(f"LINE only in the reader: {key}")
        elif key not in ours:
            differences.append(f"LINE only in the script: {key}")
        elif theirs[key] != ours[key]:
            differences.append(
                f"COUNTS: {key[0]} {key[1]} {key[2][:50]!r}: script {'counts' if theirs[key] else why_theirs[key]!r}, "
                f"reader {'counts' if ours[key] else why_ours[key]!r}"
            )
    if set(script["again"]) != set(mine["again"]):
        only_script = sorted(set(script["again"]) - set(mine["again"]))
        only_mine = sorted(set(mine["again"]) - set(script["again"]))
        if only_script:
            differences.append(f"AGAIN only in the script: {[(name[:50], script['again'][name]) for name in only_script[:6]]}" + (f" and {len(only_script) - 6} more" if len(only_script) > 6 else ""))
        if only_mine:
            differences.append(f"AGAIN only in the reader: {[(name[:50], mine['again'][name]) for name in only_mine[:6]]}" + (f" and {len(only_mine) - 6} more" if len(only_mine) > 6 else ""))
    script_tally = dict(script["tally"])
    mine_tally = dict(mine["tally2"])
    if script_tally.get("no line") is not None and script_tally.get("no line") != mine_tally.get("no line"):
        differences.append(f"TALLY (no line): script {script_tally.get('no line')}, reader {mine_tally.get('no line')}")
    script_tally.pop("no line", None)
    mine_tally.pop("no line", None)
    if script_tally != mine_tally:
        differences.append(f"TALLY: script {script_tally}, reader {mine_tally}")
    if lists:
        if len(script["with_report"]) != len(mine["with_report"]):
            differences.append(f"WITH A REPORT: script {script['with_report']}, reader {mine['with_report']}")
        if len(script["without_report"]) != len(mine["without_report"]):
            differences.append(f"WITHOUT ONE: script {script['without_report']}, reader {mine['without_report']}")
    return differences


def one(checkout: Path, tests: str, records: list[str], choices: dict[str, str], show: bool, label: str = "",
        lists: bool = False, extra: list[str] | None = None, env: dict | None = None) -> tuple[list[str], int, int]:
    code, output, error = run_script(checkout, tests, records, extra, env)
    script = read_script(code, output, error)
    if extra is not None:
        mine = {"exit": 2, "error": "the command line of the case (the reader is not given it)", "lines": [], "again": {}, "tally2": {}}
        result = None
    else:
        mine, result = read_reader(checkout, int(tests), records, choices, env)
    differences = compare(script, mine, lists)
    head = f"{label or ' '.join(Path(record).name for record in records)[:90]}: script {script['exit']}, reader {mine['exit']}"
    print(("SAME  " if not differences else "DIFF  ") + head)
    for difference in differences:
        print("      " + difference[:900])
    if show:
        print("---- the script")
        print(output + error)
        if result is not None:
            print("---- the reader")
            print(reader.show(result, int(tests)))
    return differences, script["exit"], mine["exit"]


def main(argv: list[str]) -> int:
    arguments = argv[1:]
    show = lists = False
    choices: dict[str, str] = {}
    while arguments and arguments[0].startswith("--"):
        option = arguments.pop(0)
        if option == "--show":
            show = True
        elif option == "--lists":
            lists = True
        elif option == "--choice":
            key, _, value = arguments.pop(0).partition("=")
            choices[key] = value
        elif option == "--profile":  # the readings of the script, so that only what is not yet explained shows
            assert arguments.pop(0) == "script"
            choices.update(reader.SCRIPT_PROFILE)
        elif option == "--cases":
            directory = Path(arguments.pop(0))
            wanted = arguments
            total = different = 0
            for manifest in sorted(directory.glob("*/case.json")):
                case = json.loads(manifest.read_text())
                if wanted and not any(word in case["name"] for word in wanted):
                    continue
                total += 1
                differences, code, _mine = one(
                    Path(case["checkout"]), str(case["tests"]), case["records"], case.get("choices", {}) | choices, show,
                    label=case["name"], lists=lists, extra=case.get("extra"), env=case.get("env"),
                )
                expected = case.get("expect")
                if expected is not None and code != expected:
                    print(f"      RULE: the rules say exit code {expected} ({case.get('rule', '')}); the script gives {code}")
                    differences = differences or ["rule"]
                different += bool(differences)
            print(f"{total} cases, {different} with a difference")
            return 0
    checkout, tests, records = Path(arguments[0]), arguments[1], arguments[2:]
    one(checkout, tests, records, choices, show, lists=lists)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
