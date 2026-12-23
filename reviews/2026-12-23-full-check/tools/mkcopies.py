import json, shutil, sys
from pathlib import Path
SP = Path(sys.argv[1]); C = SP / "chk/copies"; G = SP / "chk/gaps"
cands = {c["id"]: c for c in json.load(open(SP / "chk/cands-run.json"))}
extra = [
 dict(id="variant-A", name="worker that went down in a run that pytest-waves does not distribute gets an extra error (entry 144 without its crash)", file="plugin.py", rule="A run without waves settings and markers is left alone (README line 68): pytest-xdist handles the crash alone", rule_source="README.md:68; docs/design/pytest-waves-architecture.md section 2 (a run left alone) and :203", old="        if error is None or self._scheduler is None or self._scheduler.crash_item(node) is not None:\n", new="        if error is None or (self._scheduler is not None and self._scheduler.crash_item(node) is not None):\n", why_it_survives="tests/test_parallel.py:1944 asserts neither the collection errors nor the exit code", test_files=["tests/test_parallel.py"]),
 dict(id="variant-F", name="scheduler installed only for --dist load and each", file="plugin.py", rule="--dist has no effect", rule_source="README.md:73; docs/design/pytest-waves-concept.md:223", old='        if not config.getini("waves"):\n', new='        if not config.getini("waves") or config.getoption("dist") not in ("load", "each"):\n', why_it_survives="tests/test_parallel.py:275 tries load and each only", test_files=["tests/test_parallel.py"]),
]
for e in extra: cands[e["id"]] = e
out = json.load(open(SP / "chk/cands-out.json"))
ids = [i for i, r in out.items() if r["verdict"] == "SURVIVED"] + [e["id"] for e in extra]
if not (C / "plain").exists(): shutil.copytree(SP / "review/src", C / "plain", ignore=shutil.ignore_patterns("*.egg-info", "__pycache__"))
new = []
for i in ids:
    if (C / i).exists(): continue
    c = cands[i]; shutil.copytree(C / "plain", C / i); f = C / i / "pytest_waves" / c["file"]; t = f.read_text(encoding="utf-8")
    assert t.count(c["old"]) == 1, i
    f.write_text(t.replace(c["old"], c["new"]), encoding="utf-8")
    (G / f"{i}.md").write_text(f"# {i}: {c['name']}\n\nmodule: src/pytest_waves/{c['file']}; changed copy: {C}/{i} (unchanged: {C}/plain)\n\nrule: {c['rule']}\nsource given: {c['rule_source']}\n\nwhy no test notices (the proposer): {c['why_it_survives']}\nnearest test files: {', '.join(c['test_files'])}\n\n--- text taken out\n{c['old']}\n--- text put in\n{c['new']}\n", encoding="utf-8"); new.append(i)
print(json.dumps(new))
