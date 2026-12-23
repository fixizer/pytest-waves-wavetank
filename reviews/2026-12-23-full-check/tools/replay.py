"""Run the recorded failing tests of entries again, against the copy with the entry's change and without it.

replay.py ROWS OUT JOBS: the entries of the parts with at most six failing tests; those with one failing test five
times with the change, the others twice; every recorded test five times without a change (one process for each run).
A run holds the recorded tests of one entry alone; "all fail" is what the record says.
"""
import json, os, re, shutil, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
REPO = Path(os.environ["REPLAY_REPO"]); sys.path.insert(0, str(REPO / "tests")); sys.dont_write_bytecode = True
import mutation_check as mc
rows = json.load(open(sys.argv[1])); out = Path(sys.argv[2]); jobs = int(sys.argv[3])
out.mkdir(parents=True, exist_ok=True)
chosen = [r for r in rows if r["rec"].startswith("part-") and r["n"] <= 6]
by = {m.name: m for m in mc.MUTATIONS}
root = Path(tempfile.mkdtemp(prefix="replay-", dir=os.environ["REPLAY_TMP"]))
def run(source, tests):
    cmd = [sys.executable, "-m", "pytest", "--no-waves", "-q", "-p", "no:cacheprovider", "--tb=short", "-rfE", *[str(REPO / "tests") + t[5:] for t in tests]]
    start = time.time()
    d = subprocess.run(cmd, cwd=REPO, env=mc._environment(source), capture_output=True, text=True)
    failed = re.findall(r"^(?:FAILED|ERROR) (.+?)(?: - .*)?$", d.stdout.rpartition(" short test summary info ")[2], flags=re.M)
    return d.returncode, sorted(set(failed)), d.stdout, round(time.time() - start, 1)
def entry(r):
    home = root / f"e{r['no']}"; home.mkdir(); source = mc._copy(home / "src")
    m = by[r["name"]]; f = source / "pytest_waves" / m.file; t = f.read_text(encoding="utf-8")
    assert t.count(m.old) == 1; f.write_text(t.replace(m.old, m.new), encoding="utf-8")
    res = []
    for i in range(5 if r["n"] == 1 else 2):
        code, failed, text, sec = run(source, r["tests"]); res.append([code, failed == sorted(set(x for x in r["tests"] if x != "...")), len(failed), sec])
        if i == 0: (out / f"mut-{r['no']:03}.txt").write_text(text)
        if not res[-1][1]: (out / f"mut-{r['no']:03}-run{i}.txt").write_text(text)
    shutil.rmtree(home); return dict(no=r["no"], n=r["n"], runs=res)
def plain(job):
    i, tests = job
    home = root / f"p{i}"; home.mkdir(); source = mc._copy(home / "src")
    code, failed, text, sec = run(source, tests)
    if code: (out / f"plain-{i}.txt").write_text(text)
    shutil.rmtree(home); return dict(i=i, code=code, failed=failed, sec=sec)
for r in chosen: r["tests"] = [t for t in r["tests"] if t != "..."]
uniq = sorted({t for r in chosen for t in r["tests"]})
print(len(chosen), "entries", sum(len(r["tests"]) for r in chosen), "recorded tests,", len(uniq), "distinct", flush=True)
start = time.time()
with ThreadPoolExecutor(jobs) as pool:
    results = []
    for x in pool.map(entry, sorted(chosen, key=lambda r: r["n"])):
        results.append(x)
        if not all(a[1] for a in x["runs"]): print("NOT AS RECORDED", x, flush=True)
        json.dump(results, open(out / "mutated.json", "w"))
    print("mutated done", round(time.time() - start), "s", flush=True)
    chunks = [uniq[k::12] for k in range(12)]
    ps = list(pool.map(plain, [(f"{rep}-{k}", c) for rep in range(5) for k, c in enumerate(chunks)]))
json.dump(ps, open(out / "plain.json", "w"))
print("plain: runs", len(ps), "failed", [(p["i"], p["failed"]) for p in ps if p["code"]])
print("as recorded in every run:", sum(all(a[1] for a in x["runs"]) for x in results), "of", len(results), "| seconds", round(time.time() - start))
shutil.rmtree(root)
