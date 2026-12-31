"""The failing tests of the records of the check beside those of the reviewer's own sweep of the same code.

    python3 -I compare5.py ROWS SWEEP

A record lists at most four failing tests of an entry, and the sweep the first known test that failed: the two need not
have a test in common.  What is told: an entry that only one of the two has, and an entry that one test alone killed in
the check and another test in the sweep, which cannot both be right.
"""
import json, re, sys
rows = json.load(open(sys.argv[1]))
sweep, into = {}, None
for line in open(sys.argv[2], encoding="utf-8"):
    found = re.match(r"(killed|SURVIVED|STALE|BROKEN) +(.*)$", line.rstrip("\n"))
    if found:
        name = re.sub(r": (?:tests failed: \d+|all tests passed|.*exit code.*)$", "", found[2])
        into = sweep.setdefault(name, dict(verdict=found[1], tests=[]))
    elif into is not None and line.startswith(" " * 12) and line.strip() != "...":
        into["tests"].append(line.strip())
    elif line.strip():
        into = None
check = {r["name"]: r for r in rows if not r["by_name"] and r["xdist"] == "3.9.0"}
print(len(check), "entries in the check,", len(sweep), "in the sweep; only in the check:", len(set(check) - set(sweep)), "only in the sweep:", len(set(sweep) - set(check)))
print("other verdicts:", [(n, check[n]["verdict"], sweep[n]["verdict"]) for n in check if n in sweep and check[n]["verdict"] != sweep[n]["verdict"]])
one = [n for n in check if check[n]["failed"] == 1 and n in sweep]
apart = [n for n in one if sweep[n]["tests"] and not set(sweep[n]["tests"]) & set(check[n]["tests"])]
print("killed by one test alone:", len(one), "; by another one in the sweep:", len(apart))
for n in apart:
    print("  ", check[n]["number"], n, "\n      check:", check[n]["tests"], "\n      sweep:", sweep[n]["tests"])
more = [n for n in check if n in sweep and check[n]["failed"] and check[n]["failed"] <= 4 and not set(sweep[n]["tests"]) <= set(check[n]["tests"])]
print("with at most four failing tests, all of them listed, and a test of the sweep not among them:", len(more))
for n in more:
    print("  ", check[n]["number"], n, "\n      check:", check[n]["tests"], "\n      sweep:", sweep[n]["tests"])
