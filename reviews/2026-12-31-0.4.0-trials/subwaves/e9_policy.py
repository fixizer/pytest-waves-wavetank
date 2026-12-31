"""e9: the policy, selections and the configuration errors, in one process and with -n 3.

waves = ["a/{1, 2}", "b/{1, 2}", "c"]: one module in each subwave and in c, two modules in a/2 and in b/2.  Compares the outcome,
the reason of the skip and report.waves of every test between the two modes.  DECIDED: by the user on 2026-12-22.  TO CONFIRM: a
rule that follows from it.  QUESTION: the recommended answer to a question for the user.

Usage: python e9_policy.py PYTHON SRC
"""
from __future__ import annotations

import concurrent.futures
import sys

import scen

SRC = scen.start(*sys.argv[1:3])
PLACES = ["a/1", "a/2", "b/1", "b/2", "c"]
W = ["a/{1, 2}", "b/{1, 2}", "c"]
PROJECT = scen.WORK / "e9"
CASES: list[tuple[str, tuple, dict]] = []  # a title that stands alone, or a case for try_it


def project(waves: list[str], continue_on_failure: list[str], default: str = "", extra: dict[str, str] | None = None,
            places: list[str] | None = None) -> dict[str, str]:
    lines = [f"waves = {waves!r}", f"waves_continue_on_failure = {continue_on_failure!r}"]
    if default:
        lines.append(f"waves_default = {default!r}")
    files = {"pyproject.toml": "[tool.pytest]\n" + "\n".join(lines) + "\n"}
    for wave in PLACES:
        name = wave.replace("/", "")
        for module in ("", "x") if wave in ("a/2", "b/2") else ("",):
            files[f"tests/test_{name}{module}.py"] = f"""
import pytest
from scenlib import step
pytestmark = pytest.mark.wave({wave!r})
def test_one(): step("{name}{module}", 0.1)
def test_two(): step("{name}{module}_two", 0.1)
"""
    files.update(extra or {})
    return files


def case(*values, **options) -> None:
    CASES.append(("", values, options))


def try_it(number: int, title: str, continue_on_failure: list[str], fail: str, args: list[str] | None = None, waves: list[str] = W,
           **options) -> list[str]:
    """Run one case in both modes, and give the lines to print."""
    directory = PROJECT / str(number)
    lines = [f"## {title}: waves {waves}, continue on failure {continue_on_failure}, failing: {fail or 'none'}, args: {args or []}"]
    scen.make(directory, project(waves, continue_on_failure, **options))
    results = {}
    for name, mode in (("seq", []), ("-n 3", ["-n", "3"])):
        results[name] = result = scen.run(directory, [*mode, *(args or [])], fail=fail, src=SRC)
        if result["exit"] in (3, 4):
            errors = [line for line in result["out"].splitlines() if line.startswith("ERROR") or "INTERNALERROR" in line]
            lines.append(f"  [{name}] exit {result['exit']}: {' | '.join(errors)[:400]}")
        else:
            lines.append(f"  [{name}] exit {result['exit']}: {scen.outcome_line(result)}")
    first, second = results["seq"], results["-n 3"]
    same = all(first[key] == second[key] for key in ("exit", "outcomes", "reasons", "attributes"))
    lines.append(f"  same outcomes, skip reasons and report.waves in both modes: {same}")
    lines += [f"     skip reason: {reason}" for reason in sorted(set(filter(None, first["reasons"].values())))]
    skips = {str(attribute["skip"]) for attribute in first["attributes"].values() if attribute["skip"]}
    lines += [f"     report.waves skip: {skip}" for skip in sorted(skips)]
    if first["spans"] and second["spans"]:
        names = [place.replace("/", "") for place in (options.get("places") or PLACES)]
        ran = [name for name in names if any(scen.short(test).startswith(name) for test in second["spans"])]
        barriers = all(scen.before(second, one, other) for one, other in zip(names, names[1:]) if one in ran and other in ran)
        workers = len({span["w"] for span in second["spans"].values()})
        lines.append(f"     -n 3: every test of a step ended before the next step began: {barriers}; workers: {workers}")
    return lines


def marked(name: str, wave: str) -> dict[str, str]:
    return {f"tests/test_{name}.py": f"import pytest\nfrom scenlib import step\n@pytest.mark.wave({wave!r})\ndef test_one(): step({name!r}, 0.1)\n"}


if __name__ == "__main__":
    case("1 all pass", [], "")
    case("2 a/1 fails: a/2 blocked by a/1; b and c blocked by a", [], "a1")
    case("3 a/1 fails, a continues: a/2 blocked, b and c run", ["a"], "a1")
    case("4 a/1 fails, a/1 continues: a/2 runs, b and c blocked", ["a/1"], "a1")
    case("5 a/1 fails, a/1 and a continue: everything runs", ["a/1", "a"], "a1")
    case("6 a/2 fails (one of its two groups): b blocked", [], "a2x")
    case("7 b/1 fails, b continues: b/2 blocked, c runs", ["b"], "b1")
    case("8 selection: only b and c", [], "", ["-k", "test_b or test_c"])
    case("9 selection: only a/2 and c, a/2 fails", [], "a2", ["-k", "test_a2 or test_c."])
    case("10 a/2 fails, a/2 and a continue: everything after it runs", ["a/2", "a"], "a2")
    case("11 the last subwave of the last wave fails and continues: as without it", ["b/2"], "b2", waves=["c", "a/{1, 2}", "b/{1, 2}"],
         places=["c", "a/1", "a/2", "b/1", "b/2"])
    case("12 a wave with / in its name that is not divided fails: everything after it is blocked by it", [], "db",
         waves=["install/db", *W], extra=marked("db", "install/db"))
    case("13 the same wave continues: everything runs", ["install/db"], "db", waves=["install/db", *W], extra=marked("db", "install/db"))
    CASES.append(("## configuration errors", (), {}))
    case("TO CONFIRM: a test directly in a divided wave", [], "", extra=marked("p", "a"))
    case("TO CONFIRM: waves_default names a divided wave", [], "", default="a")
    case("DECIDED: a third level, nested braces", [], "", waves=["a/{1, 2/{x, y}}", "b/{1, 2}", "c"])
    case("DECIDED: a third level, / in a subwave", [], "", waves=["a/{1, 2/x}", "b/{1, 2}", "c"])
    case("DECIDED: / in the name of a divided wave", [], "", waves=["x/a/{1, 2}", "b/{1, 2}", "c"])
    case("TO CONFIRM: a wave with and without subwaves", [], "", waves=["a", "a/{1, 2}", "b/{1, 2}", "c"])
    case("TO CONFIRM: a wave divided twice", [], "", waves=["a/{1}", "b/{1, 2}", "a/{2}", "c"])
    case("TO CONFIRM: a subwave declared twice", [], "", waves=["a/{1, 2, 1}", "b/{1, 2}", "c"])
    case("TO CONFIRM: empty braces", [], "", waves=["a/{}", "b/{1, 2}", "c"])
    case("TO CONFIRM: a brace that is not closed", [], "", waves=["a/{1, 2", "b/{1, 2}", "c"])
    case("a subwave that is not declared, in a marker", [], "", extra=marked("u", "a/3"))
    case("a subwave that is not declared, in waves_continue_on_failure", ["a/9"], "")
    case("QUESTION: a wave of its own that reads like a subwave", [], "", waves=["a/{1, 2}", "a/3", "b/{1, 2}", "c"])
    case("QUESTION: a space in the name of a subwave (a missing comma)", [], "", waves=["a/{1 2}", "b/{1, 2}", "c"])
    case("QUESTION: the last subwave alone in waves_continue_on_failure, where another wave follows", ["a/2"], "a2")
    CASES.append(("## accepted", (), {}))
    case("QUESTION: a comma after the last subwave", [], "", waves=["a/{1, 2,}", "b/{1, 2}", "c"])
    with concurrent.futures.ThreadPoolExecutor(6) as pool:
        runs = [title or pool.submit(try_it, number, *values, **options) for number, (title, values, options) in enumerate(CASES)]
        for run in runs:
            print(run if isinstance(run, str) else "\n".join(run.result()))
