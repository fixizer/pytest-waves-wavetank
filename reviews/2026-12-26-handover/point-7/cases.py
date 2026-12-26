"""cases.py [CODE=SRC ...] [--only WORD]: run the projects below in one process and with -n 2, with each code, side by side.

For each run: the exit code, the outcomes, the bodies that ran (files ran-*), the first line of an error, and, with LOGS=1, what a
trailing plugin saw of report.waves (waves.log).  Each run has a copy of its project of its own.

The Pythons come from the environment: PY has pytest, pytest-xdist and pytest-waves; PLUGPY has pytest-rerunfailures and anyio
as well, SCHEMPY schemathesis, both without the entry point of pytest-waves (they get "-p pytest_waves.plugin").
"""
import concurrent.futures as cf
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
TMP = Path(os.environ.get("CASES_TMP", HERE / "tmp"))
MAIN = os.environ.get("PY", sys.executable)
PLUG, SCHEM = os.environ.get("PLUGPY", MAIN), os.environ.get("SCHEMPY", MAIN)
RERUN = ["-p", "no:anyio", "--reruns", "1"]
# name: (project, python, environment, arguments)
CASES = {
    "first-rename": ("a-first", MAIN, {"WHAT": "rename"}, []),
    "first-add": ("a-first", MAIN, {"WHAT": "add"}, []),
    "first-replace": ("a-first", MAIN, {"WHAT": "replace"}, []),
    "after-rename": ("a-first", MAIN, {"WHAT": "rename", "FIRST": "0"}, []),
    "after-add": ("a-first", MAIN, {"WHAT": "add", "FIRST": "0"}, []),
    "after-replace": ("a-first", MAIN, {"WHAT": "replace", "FIRST": "0"}, []),
    "after-add-no-waves": ("a-first", MAIN, {"WHAT": "add", "FIRST": "0"}, ["--no-waves"]),
    "after-replace-no-waves": ("a-first", MAIN, {"WHAT": "replace", "FIRST": "0"}, ["--no-waves"]),
    "after-replace-plan": ("a-first", MAIN, {"WHAT": "replace", "FIRST": "0"}, ["--waves-plan"]),
    "after-replace-co": ("a-first", MAIN, {"WHAT": "replace", "FIRST": "0"}, ["--collect-only", "-q"]),
    "sub": ("a-sub", MAIN, {}, []),
    "blocked": ("blocked", MAIN, {}, []),
    "blocked-x": ("blocked", MAIN, {}, ["-x"]),
    "stays": ("stays", MAIN, {}, []),
    "stays-reruns": ("stays", PLUG, {}, RERUN),
    "wrap-setup": ("wrapsetup", MAIN, {"HOOK": "setup"}, []),
    "wrap-protocol": ("wrapsetup", MAIN, {"HOOK": "protocol"}, []),
    "outside-after": ("outside", MAIN, {"WHERE": "after"}, []),
    "outside-before": ("outside", MAIN, {"WHERE": "before"}, []),
    "outside-worker": ("outside-worker", MAIN, {}, []),
    "crashname": ("crashname", MAIN, {}, []),
    "turned": ("turned", MAIN, {}, []),
    "anew": ("anew", MAIN, {}, []),
    "anew-sub": ("anew-sub", MAIN, {}, []),
    "late": ("late", MAIN, {}, []),
    "collerr": ("collerr", MAIN, {}, []),
    "collerr-continue": ("collerr", MAIN, {}, ["--continue-on-collection-errors"]),
    "cut": ("cut", MAIN, {}, []),
    "swap": ("swap", MAIN, {}, []),
    "moved-in-group": ("moved", MAIN, {"HOW": "in-group"}, []),
    "moved-groups": ("moved", MAIN, {"HOW": "groups"}, []),
    "moved-last-in-group": ("moved", MAIN, {"HOW": "in-group", "LAST": "1"}, []),
    "moved-last-groups": ("moved", MAIN, {"HOW": "groups", "LAST": "1"}, []),
    "moved-last-all": ("moved", MAIN, {"HOW": "all", "LAST": "1"}, []),
    "early-rename": ("early", MAIN, {"WHAT": "rename"}, []),
    "early-add": ("early", MAIN, {"WHAT": "add"}, []),
    "early-move": ("early", MAIN, {"WHAT": "move"}, []),
    "same-id": ("same-id", MAIN, {}, []),
    "two-ids-wave": ("two-ids", MAIN, {"WHAT": "wave"}, []),
    "two-ids-group": ("two-ids", MAIN, {"WHAT": "group"}, []),
    "two-ids-none": ("two-ids", MAIN, {"WHAT": "none"}, []),
    "start": ("start", MAIN, {}, []),
    "start-waves": ("start-waves", MAIN, {}, []),
    "start-inner": ("start-inner", MAIN, {}, []),
    "own-loop": ("own-loop", MAIN, {}, []),
    "own-after": ("own", MAIN, {"WHEN": "after"}, []),
    "own-after-fails": ("own", MAIN, {"WHEN": "after", "FAIL": "1"}, []),
    "own-before": ("own", MAIN, {"WHEN": "before"}, []),
    "own-no-waves": ("own", MAIN, {"WHEN": "after"}, ["--no-waves"]),
    "other-id": ("other-id", MAIN, {"TO": "test_b"}, []),
    "other-id-late": ("other-id", MAIN, {"TO": "test_c"}, []),
    "other-id-back": ("other-id", MAIN, {"TO": "test_b", "BACK": "1"}, []),
    "copies": ("copies", PLUG, {"WHERE": "nowhere"}, RERUN),
    "copies-fixture": ("copies", PLUG, {"WHERE": "fixture"}, RERUN),
    "copies-protocol": ("copies", PLUG, {"WHERE": "protocol"}, RERUN),
    "repeated-each": ("repeated", MAIN, {"HOW": "each", "WAVE": "main"}, []),
    "repeated-run": ("repeated", MAIN, {"HOW": "run", "WAVE": "main"}, []),
    "repeated-run-waves": ("repeated", MAIN, {"HOW": "run", "WAVE": "setup"}, []),
    "repeated-last-run": ("repeated", MAIN, {"HOW": "run", "WAVE": "main", "LAST": "1"}, []),
    "neighbour": ("neighbour", MAIN, {}, []),
    "neighbour-last": ("neighbour", MAIN, {"LAST": "1"}, []),
    "gone-after": ("gone-after", MAIN, {}, []),
    "gone-after-no-waves": ("gone-after", MAIN, {}, ["--no-waves"]),
    "nowaves": ("nowaves", MAIN, {}, []),
    "p7-crash": ("p7-crash", MAIN, {}, ["-p", "plug"]),
    "p7-stop": ("p7-stop", MAIN, {}, ["-p", "plug"]),
    "p7-rerun": ("p7-rerun", PLUG, {}, ["-p", "plug", *RERUN]),
    "p7-rerun2": ("p7-rerun2", PLUG, {}, ["-p", "plug", *RERUN]),
    "anyio": ("anyio", PLUG, {}, []),
    "anyio-auto": ("anyio", PLUG, {}, ["-o", "anyio_mode=auto"]),
    "anyio-no-waves": ("anyio", PLUG, {}, ["--no-waves"]),
    "schem": ("schem", SCHEM, {}, []),
    "schem-no-waves": ("schem", SCHEM, {}, ["--no-waves"]),
}


def run(job):
    code, src, name, mode = job
    project, python, environment, arguments = CASES[name]
    work = Path(tempfile.mkdtemp(prefix=f"{code}-{name}-", dir=TMP))
    shutil.copytree(HERE / "projects" / project, work / "p")
    env = {k: v for k, v in os.environ.items() if k not in ("PYTEST_ADDOPTS", "CI")}
    env |= {"PYTHONDONTWRITEBYTECODE": "1", "PYTHONPATH": src, "TMPDIR": str(work), "COLUMNS": "200", **environment}
    parallel = ["-n", "2"] if mode == "n2" else []
    env["PYTHONPATH"] += f":{work / 'p'}"
    if python != MAIN:  # no entry point there
        arguments = ["-p", "pytest_waves.plugin", *arguments]
    try:
        done = subprocess.run([python, "-m", "pytest", "-p", "no:cacheprovider", *os.environ.get("PLUG", "").split(), *arguments, *parallel],
                              cwd=work / "p", env=env, capture_output=True, text=True, timeout=int(os.environ.get("LIMIT", "90")))
        out, code_ = done.stdout + done.stderr, done.returncode
    except subprocess.TimeoutExpired as late:
        out, code_ = str(late.stdout), "HANGS"
    ends = [line.strip("= ") for line in out.splitlines() if re.search(r"^=+ .*(passed|failed|skipped|error|no tests|deselected).* in [\d.]+s", line)]
    if not ends:
        ends = [line for line in out.splitlines() if re.search(r"\d+ (passed|failed|tests? collected|error)", line)][-1:]
    error = next((line for line in out.splitlines() if re.match(r"(F|\.|s|E|R)*ERROR: |INTERNALERROR> \w*(Error|Exception)", line)), "")
    bodies = sorted(p.name[4:] for p in (work / "p").rglob("ran-*"))
    logs = []
    for log in [*(work / "p").rglob("waves.log"), *(work / "p").rglob("seen.txt")]:
        for line in log.read_text().splitlines():
            logs.append(re.sub(r"\{'wave': '(\w+)', 'group': [^}]*\}, 'skip': (None|\{'kind': '(\w+)').*", lambda m: f"{m[1]}/{m[3] or '-'}", line))
    shutil.rmtree(work, ignore_errors=True)
    summary = re.sub(r" in [\d.]+s.*", "", ends[-1]) if ends else "?"
    return job, code_, summary, bodies, re.sub(r"^[F.sER]*(ERROR|INTERNAL)", r"\1", error)[:int(os.environ.get("WIDTH", "110"))], logs


def main():
    args = sys.argv[1:]
    only = args[args.index("--only") + 1] if "--only" in args else ""
    codes = dict(arg.split("=", 1) for arg in args if "=" in arg)
    TMP.mkdir(exist_ok=True)
    jobs = [(code, src, name, mode) for name in CASES if only in name for mode in ("one", "n2") for code, src in codes.items()]
    with cf.ThreadPoolExecutor(int(os.environ.get("JOBS", "10"))) as pool:
        found = {job: rest for job, *rest in pool.map(run, jobs)}
    for name in CASES:
        if only not in name:
            continue
        print(f"## {name}")
        for code, src in codes.items():
            for mode in ("one", "n2"):
                exit_, summary, bodies, error, logs = found[(code, src, name, mode)]
                line = f"  {code:<5}{mode:<4} exit {exit_}  {summary}"
                if bodies:
                    line += f"  | ran {', '.join(bodies)}"
                if error:
                    line += f"  | {error}"
                print(line)
                if logs and "LOGS" in os.environ:
                    for one in logs:
                        print("            ", one)


main()
