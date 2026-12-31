"""The outputs of all5.py: which failures of an entry are no crash of the changed code?   python -I twelve5.py OUT ...

Reads the saved outputs with the reader of kinds5.py.  A failure is a crash where the run inside the test ended with an
internal error; every other one is an assertion on what the run did or said.
"""
import collections, re, sys
from pathlib import Path
source = Path(__file__).with_name("kinds5.py").read_text()
exec(source[source.index("ERRORS = "):source.index("done, missing = ")])
for out in map(Path, sys.argv[1:]):
    for p in sorted(out.glob("[0-9]*.txt")):
        text = p.read_text(encoding="utf-8")
        failed = {m for m in re.findall(r"^(?:FAILED|ERROR) (.+?)(?: - .*)?$", text, re.M) if m.startswith("tests/")}
        found = [(n, *kind(b)) for n, b in sections(text, {t.partition("::")[2] for t in failed})]
        count = collections.Counter(k[1] for k in found)
        print(f"\n=== {p.stem}: {len(failed)} failed, {len(found)} read, {dict(count)}")
        plain = collections.defaultdict(list)
        for name, what, line, crash in found:
            if what == "assertion": plain[name.partition("[")[0]].append(line)
        for name, lines in list(plain.items())[:6]:
            print(f"   {len(lines)} x {name}\n        {lines[0][:230]}")
        if len(plain) > 6: print(f"   ... and {len(plain) - 6} more tests")
