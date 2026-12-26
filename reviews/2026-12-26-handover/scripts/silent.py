"""silent.py OUT.json NAME=SRC... -- FILE.py...: the cases of tab.py, each run once without one of its tests, told to pytest (--deselect) and not told (silentdrop.py)."""
import concurrent.futures, importlib.util, json, os, shutil, subprocess, sys, tempfile
from pathlib import Path
import tab
from tab import INI, of_group, pytest, text_of

def do(task):
    name, case, srcs = task
    work = Path(tempfile.mkdtemp(prefix="sil-")); folder = work / "p"; folder.mkdir()
    try:
        for path, text in {"pytest.ini": INI, **case.files}.items():
            (folder / path).parent.mkdir(parents=True, exist_ok=True); (folder / path).write_text(text)
        any_src = next(iter(srcs.values()))
        code, out, ran = pytest(folder, any_src, case.options, case.base, waves=False)
        if code not in (0, 5): return {"case": name, "broken": f"{code}"}
        need = of_group(case, ran)
        if case.alone:
            c, _, theirs = pytest(folder, any_src, case.options, [case.file], waves=False)
            need |= of_group(case, theirs) if c in (0, 5) else set()
        rows = []; seen = set()
        for t in ran:
            if not of_group(case, [t]) or t["nodeid"] in seen or len(seen) >= 12: continue
            seen.add(t["nodeid"])
            for how, arguments in (("told", [*case.base, "--deselect", t["nodeid"]]), ("silent", [*case.base, "-p", "silentdrop", "--silent-drop", t["nodeid"]])):
                code, out, left = pytest(folder, any_src, case.options, arguments, waves=False)
                if code not in (0, 5): continue
                mine = of_group(case, left)
                should = "passes" if not mine or mine >= need else "partial selection"
                row = {"without": t["nodeid"], "how": how, "should": should}
                for version, src in srcs.items():
                    row[version] = text_of(*pytest(folder, src, case.options, arguments)[:2])[0]
                rows.append(row)
        return {"case": name, "rows": rows}
    except subprocess.TimeoutExpired: return {"case": name, "broken": "timeout"}
    finally: shutil.rmtree(work, ignore_errors=True)

cut = sys.argv.index("--"); srcs = {one.split("=")[0]: Path(one.split("=")[1]) for one in sys.argv[2:cut]}
cases = {}
for file in sys.argv[cut + 1:]:
    spec = importlib.util.spec_from_file_location(Path(file).stem, file); module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    for name, case in module.CASES.items():
        if os.environ.get("ONLY", "") in name: cases[f"{Path(file).stem}: {name}"] = case
with concurrent.futures.ThreadPoolExecutor(int(os.environ.get("JOBS", 14))) as pool: results = list(pool.map(do, [(n, c, srcs) for n, c in cases.items()]))
Path(sys.argv[1]).write_text(json.dumps(results, indent=1))
print(len(results), "cases,", sum(len(r.get("rows", [])) for r in results), "runs,", [r["case"] for r in results if "broken" in r])
for how in ("told", "silent"):
    for version in srcs:
        rows = [(r["case"], row) for r in results for row in r.get("rows", []) if row["how"] == how]
        passed = [(c, row) for c, row in rows if row["should"] != "passes" and row[version] == "passes"]
        refused = [(c, row) for c, row in rows if row["should"] == "passes" and row[version] != "passes"]
        other = [(c, row) for c, row in rows if row[version].startswith(("INTERNAL", "exit"))]
        print(f"{how:7} {version:5} of {len(rows)}: passes without a test {len(passed)} runs of {len({c for c, _ in passed})} cases; refused with all {len(refused)}; other errors {len(other)}")
