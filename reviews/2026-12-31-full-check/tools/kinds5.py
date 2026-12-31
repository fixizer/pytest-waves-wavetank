"""Read the saved outputs of how5.py once more: how does each entry die?  (reads only, runs nothing)

    python -I kinds5.py OUT [LIMIT]

how5.py split the failures at headers of three underscores and more; pytest writes one where the name is long.  Here the
headers are those of the tests that failed (from how.json), and no line of an inner run is taken for one.
"""
import collections, json, re, sys
from pathlib import Path

out = Path(sys.argv[1])
rows = json.load(open(out / "how.json"))
ERRORS = r"(?:NameError|AttributeError|TypeError|KeyError|IndexError|ValueError|UnboundLocalError|ImportError|ModuleNotFoundError|RecursionError|RuntimeError|NotImplementedError|StopIteration|SyntaxError|IndentationError|AssertionError|FileNotFoundError|OSError|JSONDecodeError|UsageError|INTERNALERROR|Exception|[A-Z]\w*Error)"

def sections(text, names):
    body = text.partition("= FAILURES =")[2] or text.partition("= ERRORS =")[2]
    body = body.rpartition("= short test summary info =")[0] or body
    found, name, lines = [], None, []
    for line in body.splitlines():
        m = re.match(r"^_+ (?:ERROR at \w+ of )?(.+?) _+$", line)
        if m and m[1] in names:
            if name is not None:
                found.append((name, "\n".join(lines)))
            name, lines = m[1], []
        else:
            lines.append(line)
    if name is not None:
        found.append((name, "\n".join(lines)))
    return found

def kind(text):
    own = re.split(r"(?m)^-+ Captured \w+ \w+ -+$", text)[0]
    captured = text[len(own):]
    errors = [e for e in re.findall(r"^E   +(\S.*)$", own, re.M)]
    line = (errors or [""])[0][:260]
    if re.search(r"TimeoutExpired|did not end within|Hung\b|Timeout >|pexpect.*TIMEOUT", own):
        return "time", line, ""
    if "INTERNALERROR" in captured:
        # the last line of the first traceback says what was raised; the frames say where
        block = [l for l in captured.splitlines() if l.startswith("INTERNALERROR>")]
        raised = [l for l in block if re.match(rf"INTERNALERROR> (?:[\w.]+\.)?{ERRORS}\b", l)]
        frames = [l for l in block if re.search(r"pytest_waves/\w+\.py", l)]
        return "internal error", line, ((raised or [""])[-1][15:260] + "   <- " + (frames[-1].strip()[-90:] if frames else "no frame of pytest_waves"))
    crash = re.search(rf"(?s)pytest_waves/\w+\.py.{{0,600}}?\b({ERRORS}\b[^\n]*)", captured)
    if crash:
        return "error in the plugin", line, crash[1][:240]
    return "assertion", line, ""

done, missing = [], []
for r in rows:
    text = (out / f"{r['number']:04}.txt").read_text(encoding="utf-8")
    r["again"] = [t for t in r["again"] if t.startswith("tests/")]  # with tracebacks the inner runs' "FAILED" lines are printed too
    names = {t.partition("::")[2] for t in r["again"]}
    kinds = [(n, *kind(b)) for n, b in sections(text, names)]
    if len(kinds) != len(r["again"]):
        missing.append((r["number"], len(kinds), len(r["again"])))
    done.append(dict(r, kinds=kinds))
json.dump(done, open(out / "kinds.json", "w"), indent=1)
print(len(done), "entries;", sum(len(r["kinds"]) for r in done), "failures read of", sum(len(r["again"]) for r in done), "; not all read:", missing[:20])
print("failures:", dict(collections.Counter(k[1] for r in done for k in r["kinds"])))
sets = collections.Counter(tuple(sorted({k[1] for k in r["kinds"]})) for r in done)
for k, n in sets.most_common():
    print(f"{n:5}", k)
odd = [r for r in done if not any(k[1] == "assertion" for k in r["kinds"])]
print(len(odd), "entries without a plain assertion among the listed failures")
json.dump(odd, open(out / "odd.json", "w"), indent=1)
