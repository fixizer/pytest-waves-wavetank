"""What the trials share: write a small project, run it, and read back what ran.

For every test: its outcome, the reason of its skip, its report.waves, and when it started and ended on which worker.  The code
under test is the src directory of a checkout with prototype.patch, which goes first on PYTHONPATH.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path

PYTHON = ""  # the interpreter, set by start
WORK = Path(os.environ.get("TRIALS_WORK", "work")).resolve()  # the projects of the trials; it may be removed afterwards

CONFTEST = '''
import json, os, time
import pytest

LOG = os.environ["SCEN_LOG"]
WORKER = os.environ.get("PYTEST_XDIST_WORKER", "seq")


def _write(record):
    with open(LOG, "a") as file:
        file.write(json.dumps(record) + "\\n")


@pytest.fixture(autouse=True)
def _trace(request):
    _write({"ev": "start", "id": request.node.nodeid, "t": time.time(), "w": WORKER})
    yield
    _write({"ev": "end", "id": request.node.nodeid, "t": time.time(), "w": WORKER})


def pytest_runtest_logreport(report):
    if WORKER != "seq":
        return  # the controller of a parallel run, or the run in one process, writes the outcomes
    if report.when == "call" or report.outcome != "passed":
        reason = report.longrepr[2] if report.skipped and isinstance(report.longrepr, tuple) else None
        _write({"ev": "report", "id": report.nodeid, "when": report.when, "outcome": report.outcome,
                "waves": getattr(report, "waves", None), "reason": reason})
'''

SCENLIB = '''
import os, time


def step(name, seconds=0.0):
    """Sleep, then fail if the trial asks this step to fail."""
    if seconds:
        time.sleep(seconds)
    assert name not in os.environ.get("SCEN_FAIL", "").split(","), f"step {name} fails on request"
'''


def start(python: str, src: str) -> str:
    """Set the interpreter, and see that its pytest loads pytest-waves, and that from ``src``: without the plugin every trial would pass."""
    global PYTHON
    PYTHON = python
    code = "import sys, pytest, xdist, pytest_waves; print(sys.version.split()[0], pytest.__version__, xdist.__version__, pytest_waves.__path__[0])"
    env = dict(os.environ, PYTHONPATH=src, PYTHONDONTWRITEBYTECODE="1")
    seen = subprocess.run([python, "-c", code], env=env, capture_output=True, text=True, check=True).stdout.split()
    markers = subprocess.run([python, "-m", "pytest", "--markers"], cwd="/", env=env, capture_output=True, text=True, check=True).stdout
    if not Path(seen[3]).is_relative_to(Path(src).resolve()) or "@pytest.mark.wave(" not in markers:
        raise SystemExit(f"pytest-waves does not come from {src}: {seen[3]}, or pytest does not load it: install it in the environment of {python}")
    print(f"Python {seen[0]}, pytest {seen[1]}, pytest-xdist {seen[2]}")
    return src


def make(project: Path, files: dict[str, str]) -> None:
    if project.exists():
        shutil.rmtree(project)
    project.mkdir(parents=True)
    (project / "conftest.py").write_text(CONFTEST)
    (project / "scenlib.py").write_text(SCENLIB)
    for name, text in files.items():
        path = project / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)


def environment(log: Path, fail: str, src: str) -> dict[str, str]:
    env = dict(os.environ, SCEN_LOG=str(log), SCEN_FAIL=fail, PYTHONDONTWRITEBYTECODE="1", PYTHONPATH=src)
    env.pop("PYTEST_ADDOPTS", None)
    return env


def run(project: Path, args: list[str], fail: str = "", src: str = "", timeout: int = 120) -> dict:
    log = project / "run.log"
    if log.exists():
        log.unlink()
    command = [PYTHON, "-m", "pytest", "-p", "no:cacheprovider", "-q", *args]
    done = subprocess.run(command, cwd=project, env=environment(log, fail, src), capture_output=True, text=True, timeout=timeout)
    records = [json.loads(line) for line in log.read_text().splitlines()] if log.exists() else []
    outcomes: dict[str, str] = {}
    reasons: dict[str, str] = {}
    attributes: dict[str, object] = {}
    spans: dict[str, dict] = {}
    for record in records:
        test = record["id"]
        if record["ev"] in ("start", "end"):
            spans.setdefault(test, {"w": record["w"]})[record["ev"]] = record["t"]
            continue
        if record["outcome"] == "failed":
            outcomes[test] = "F" if record["when"] == "call" else "E"
        elif record["outcome"] == "skipped":
            outcomes.setdefault(test, "S")
            reasons[test] = record["reason"]
        else:
            outcomes.setdefault(test, "P")
        if record["waves"] is not None and (record["when"] == "setup" or test not in attributes):
            attributes[test] = record["waves"]
    return {"exit": done.returncode, "out": done.stdout + done.stderr, "outcomes": outcomes, "reasons": reasons,
            "attributes": attributes, "spans": spans}


def short(test: str) -> str:
    """tests/test_login.py::test_login -> login.login"""
    path, _, rest = test.partition("::")
    return Path(path).stem.removeprefix("test_") + "." + rest.replace("test_", "").replace("::", ".")


def outcome_line(result: dict) -> str:
    return " ".join(f"{short(test)}={outcome}" for test, outcome in sorted(result["outcomes"].items()))


def before(result: dict, first: str, then: str) -> bool:
    """Whether every test whose short name starts with ``first`` ended before any starting with ``then`` began."""
    spans = {short(test): span for test, span in result["spans"].items()}
    ends = [span["end"] for name, span in spans.items() if name.startswith(first)]
    starts = [span["start"] for name, span in spans.items() if name.startswith(then)]
    return bool(ends) and bool(starts) and max(ends) <= min(starts)
