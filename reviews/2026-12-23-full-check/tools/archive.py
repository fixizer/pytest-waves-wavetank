import json, re, shutil, sys
from pathlib import Path
SP = Path(sys.argv[1]); D = SP / "wavetank/reviews/2026-12-23-full-check"; full = str(SP)
def clean(t): 
    t = t.replace(full, "$SP"); return re.sub(r"$SP(cut)'\"`)]*", "$SP(cut)", t)
for x in ("records", "gap-tests", "bug-tests", "tools"): (D / x).mkdir(parents=True, exist_ok=True)
for f in sorted((SP / "chk/records").glob("*.txt")): shutil.copyfile(f, D / "records" / f.name)
shutil.copyfile(SP / "chk/out/worker-output.txt", D / "records/mutation-records-output.txt")
c = {x["id"]: x for x in json.load(open(SP / "chk/cands-run.json"))}
for i in ("variant-A", "variant-F"):
    t = (SP / f"chk/gaps/{i}.md").read_text(); g = lambda a, b: t.split(a, 1)[1].split(b, 1)[0]
    c[i] = dict(id=i, name=t.split("\n")[0].split(": ", 1)[1], file="plugin.py", old=g("--- text taken out\n", "\n--- text put in\n"), new=t.split("--- text put in\n")[1].rstrip("\n") + "\n", rule=g("rule: ", "\nsource"), why_it_survives=g("(the proposer): ", "\nnearest"))
v = {x["id"]: x for n in "12" for x in json.load(open(SP / f"chk/verify-{n}.json"))}
order = {"high": 0, "medium": 1, "low": 2}; rows = []; out = ["# The 55 gaps", "", "Each is a change of `src/` at 322bc21 that breaks a rule of the documents and that all 592 tests pass (the suite at `-n 4`; A and F also one by one). `gap-tests/` holds a test for each that passes on the unchanged code and fails with the change. The severity is the reviewer's: what a user would lose if the rule broke unnoticed.", ""]
gaps = [i for i in v if i in c]; gaps.sort(key=lambda i: (order[v[i]["severity"]], i))
out += ["| Gap | Severity | Module | The rule that the change breaks | Covered together with |", "|---|---|---|---|---|"]
for i in gaps: out.append(f"| {i} | {v[i]['severity']} | {c[i]['file']} | {c[i]['name'].replace('|', '/')} | {v[i]['same_gap_as'].replace('|', '/')} |")
for i in gaps:
    x, k = v[i], c[i]; test = Path(x["test_file"]); note = clean(x["note"])
    shutil.copyfile(test, D / "gap-tests" / test.name)
    (D / "gap-tests" / test.name).write_text(clean(test.read_text(encoding="utf-8")), encoding="utf-8")
    fence = "```"
    out += ["", f"## {i}: {k['name']}", "", f"* Severity: {x['severity']}. {x['verdict']}. Test: `gap-tests/{test.name}`.", f"* Rule: {clean(x['rule_quote'])}", f"* Runs: {clean(x['evidence'])}", f"* Note: {note}", "", f"`src/pytest_waves/{k['file']}`, taken out:", "", fence + "python", k["old"].strip("\n"), fence, "", "put in:", "", fence + "python", k["new"].strip("\n"), fence]
(D / "gaps.md").write_text("\n".join(out) + "\n", encoding="utf-8")
json.dump([dict(c[i], **{"verified": v[i]}) for i in gaps], open(D / "gaps.json", "w"), indent=1, ensure_ascii=False); (D / "gaps.json").write_text(clean((D / "gaps.json").read_text()))
bugs = [v[i] for i in ("plugin-2-7", "plugin-2-4", "classify-2-1", "classify-2-6-bug", "classify-1-6-extra", "classify-2-2")]
(D / "bugs-as-found.json").write_text(clean(json.dumps(bugs, indent=1, ensure_ascii=False)))
for f in (SP / "chk/gapsuite").glob("*/*bug*.py"): (D / "bug-tests" / f.name).write_text(clean(f.read_text(encoding="utf-8")), encoding="utf-8")
for f in ("judgements.json",): (D / f).write_text(clean((SP / "chk" / f).read_text()))
for f in (SP / "chk/tools").iterdir():
    if f.is_file(): (D / "tools" / f.name).write_text(clean(f.read_text(encoding="utf-8")), encoding="utf-8")
(D / "replay.txt").write_text(clean((SP / "chk/replay.log").read_text())); (D / "variants.txt").write_text(clean((SP / "chk/variants.log").read_text()))
(D / "candidates.txt").write_text(clean((SP / "chk/cands-1.log").read_text() + (SP / "chk/cands.log").read_text()))
print(len(gaps), len(list((D / "gap-tests").iterdir())), [f.name for f in (D / "bug-tests").iterdir()])
