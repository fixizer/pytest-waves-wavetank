# Paths of the reviewer's machine are shortened: W is the folder of this review there, REVIEWER that of all reviews.
# h.py runs the projects; vanish.py and fake.py (with fake5.py) are 1.4 of the block, race.py, sched.py and alone.py 1.5.  f9 is there a clone of 24ee0a0
# with second.patch and third.patch, g4 one that has guard.patch as well, w24 one of 24ee0a0, and me/repl/src-v* have the source of the releases.
"""h.py: run a small project with several sources and Pythons.  Used by the other scripts of this folder."""
import concurrent.futures as cf, os, pathlib, re, resource, shutil, signal, subprocess, sys, tempfile
M = pathlib.Path("W/me/hide"); T = M.parents[1]; S = pathlib.Path("REVIEWER/side")
PY = {"3.15": S / "env/bin/python", "3.11": S / "envs/low311/bin/python", "3.12": S / "envs/py312/bin/python", "3.13": S / "envs/py313/bin/python",
      "3.14": S / "envs/py314/bin/python", "x380": S / "envs/x380/bin/python", "main": S / "envs/pymain/bin/python", "dev": S / "envs/dev/bin/python"}
SRC = {"none": None, "0.2.1": T / "me/repl/src-v0.2.1/src", "f9": M / "tree/f9/src"}
def _limit():
    os.setsid(); resource.setrlimit(resource.RLIMIT_AS, (4_000_000_000, 4_000_000_000)); resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
def run(files, src, py, args, env=None, tmp=None, before=None, seconds=60, cwd=None, keep=False, python_args=()):
    """files: path -> text; tmp: function(top) -> value of TMPDIR; before: function(top) called before the run; gives (code, last line, output, top)"""
    top = pathlib.Path(tempfile.mkdtemp(dir=M / "tmp", prefix="r-"))
    try:
        (top / "p").mkdir(); (top / "t").mkdir()
        for f, text in files.items():
            (top / "p" / f).parent.mkdir(parents=True, exist_ok=True); (top / "p" / f).write_text(text)
        e = {k: v for k, v in os.environ.items() if not k.startswith(("PYTEST", "PYTHON"))} | {"PYTHONDONTWRITEBYTECODE": "1", "TMPDIR": str(top / "t")}
        if before: before(top)
        if tmp: e["TMPDIR"] = tmp(top)
        more = ["-p", "no:waves"]
        if SRC.get(src, src): e["PYTHONPATH"] = str(SRC.get(src, src)); more = []
        if env: e |= env
        p = subprocess.Popen(["nice", "-n", "10", str(PY[py]), *python_args, "-m", "pytest", "-p", "no:cacheprovider", "-q", "-rA", "--tb=short", *more, *args], cwd=cwd(top) if cwd else top / "p", env=e,
                             stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="surrogateescape", preexec_fn=_limit)
        try: out, _ = p.communicate(timeout=seconds); code = p.returncode
        except subprocess.TimeoutExpired: code = "TIMEOUT"; os.killpg(p.pid, signal.SIGKILL); out, _ = p.communicate()
        try: os.killpg(p.pid, signal.SIGKILL)
        except ProcessLookupError: pass
        last = [l for l in out.splitlines() if re.search(r"\b(passed|failed|errors?|skipped|no tests ran|deselected)\b.* in ", l)]
        left = sorted(str(q.relative_to(top)) for q in top.rglob("*") if "pytest-waves" in q.name or "verdict-" in q.name or "classification-" in q.name)
        return code, re.sub(r"(, \d+ warnings?)? in [\d.]+s.*", "", last[-1].strip("= ")) if last else "?", out, left
    finally:
        if not keep: shutil.rmtree(top, ignore_errors=True)
def table(jobs, workers=3):
    """jobs: list of (label, kwargs of run); prints as they come, in order"""
    with cf.ThreadPoolExecutor(workers) as pool:
        for (label, kw), r in zip(jobs, pool.map(lambda j: run(**j[1]), jobs)):
            why = [l for l in r[2].splitlines() if re.match(r"INTERNALERROR> [\w.]*(Error|Exception|Exit)", l) or l.startswith("ERROR:")]
            print(f"{label:60} {r[0]} {r[1]}" + (f"   [{why[-1][:140]}]" if why else "") + (f"   left {r[3]}" if r[3] else ""), flush=True)
