"""Run proposed changes: first the nearest test files (stop at the first failure), then, if none fails, the whole suite.

candidates.py LIST.json OUT.json [KEY ...]: LIST holds {"id", "name", "file", "old", "new", "test_files"}."""
import json, os, re, shutil, subprocess, sys, tempfile, time
from pathlib import Path
REPO = Path(os.environ["REPLAY_REPO"]); sys.path.insert(0, str(REPO / "tests")); sys.dont_write_bytecode = True
import mutation_check as mc
cands = json.load(open(sys.argv[1])); out = Path(sys.argv[2]); wanted = sys.argv[3:]
done = json.load(open(out)) if out.exists() else {}
root = Path(tempfile.mkdtemp(prefix="cand-", dir=os.environ["REPLAY_TMP"]))
def suite(source, files, *more):
    cmd = [sys.executable, "-m", "pytest", "--no-waves", "-q", "-p", "no:cacheprovider", "--tb=short", "-rfE", *more, *files]
    d = subprocess.run(cmd, cwd=REPO, env=mc._environment(source), capture_output=True, text=True)
    return d.returncode, re.findall(r"^(?:FAILED|ERROR) (.+?)(?: - .*)?$", d.stdout.rpartition(" short test summary info ")[2], flags=re.M), d.stdout + d.stderr
for c in cands:
    if c["id"] in done or wanted and c["id"] not in wanted: continue
    text = (REPO / "src/pytest_waves" / c["file"]).read_text(encoding="utf-8")
    if text.count(c["old"]) != 1 or c["old"] == c["new"]:
        done[c["id"]] = dict(verdict="STALE", n=text.count(c["old"])); print("STALE", c["id"], c["name"], flush=True); continue
    home = root / c["id"]; home.mkdir(); source = mc._copy(home / "src")
    f = source / "pytest_waves" / c["file"]; f.write_text(text.replace(c["old"], c["new"]), encoding="utf-8")
    start = time.time()
    near = [str(REPO / "tests" / Path(t.split("::")[0]).name) for t in c["test_files"]]; near = [n for n in dict.fromkeys(near) if Path(n).is_file()]
    code, failed, o = suite(source, [str(REPO / "tests")], "-n", "4", "--maxfail=4"); where = "all, -n 4"
    passed = re.search(r"(\d+) passed", o)
    if code == 0 and (not passed or passed[1] != "592" or not mc._is_used(source)): code = 99
    v = "SURVIVED" if code == 0 else "killed" if code in (1, 2) and failed else "BROKEN"  # 2: --maxfail
    done[c["id"]] = dict(verdict=v, where=where, failed=failed[:5], sec=round(time.time() - start), tail=o[-1500:] if v != "SURVIVED" else "")
    json.dump(done, open(out, "w"), indent=1); print(v, c["id"], c["name"], f"({where}, {done[c['id']]['sec']} s)", failed[:2], flush=True)
    shutil.rmtree(home)
shutil.rmtree(root, ignore_errors=True)
