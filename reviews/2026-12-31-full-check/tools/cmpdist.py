"""Compare two builds of a release inside: python -I cmpdist.py DIR1 DIR2   (each with one sdist and one wheel)

Tells every file that only one of them has, every file whose bytes differ (with the lines, where few), and for the sdist
the owners and the permissions apart from the contents.  Then what each holds: no docs, no record, no bytecode.
"""
import collections, difflib, sys, tarfile, zipfile
from pathlib import Path
a, b = map(Path, sys.argv[1:3])
def one(d, pattern):
    found = sorted(d.glob(pattern)); assert len(found) == 1, (d, pattern, found); return found[0]
def sdist(p):
    with tarfile.open(p) as t:
        return {m.name: (t.extractfile(m).read() if m.isfile() else None, m.mode, (m.uid, m.gid, m.uname, m.gname)) for m in t.getmembers()}
def wheel(p):
    with zipfile.ZipFile(p) as z:
        assert z.testzip() is None
        return {i.filename: (z.read(i), i.external_attr >> 16, ()) for i in z.infolist()}
wrong = 0
for pattern, read in (("*.tar.gz", sdist), ("*.whl", wheel)):
    pa, pb = one(a, pattern), one(b, pattern)
    x, y = read(pa), read(pb)
    print(f"== {pa.name} | {pb.name}: {'the same name' if pa.name == pb.name else 'NAMES DIFFER'}; {len(x)} and {len(y)} members")
    wrong += pa.name != pb.name
    for only, where in ((set(x) - set(y), a), (set(y) - set(x), b)):
        for n in sorted(only): print("   only in", where, n); wrong += 1
    for n in sorted(set(x) & set(y)):
        if x[n][0] != y[n][0]:
            wrong += 1
            print("   differs:", n)
            for l in list(difflib.unified_diff(x[n][0].decode(errors="replace").splitlines(), y[n][0].decode(errors="replace").splitlines(), lineterm="", n=0))[2:14]: print("      ", l[:200])
    modes = collections.Counter((oct(x[n][1]), oct(y[n][1])) for n in set(x) & set(y) if x[n][1] != y[n][1])
    print("   permissions that differ:", dict(modes) or "none", "; owners:", {v[2] for v in x.values()} | {v[2] for v in y.values()} if pattern.endswith("gz") else "-")
    tops = collections.Counter("/".join(n.split("/")[1 if pattern.endswith("gz") else 0:][:1]) for n in x)
    print("   holds:", dict(tops))
    for n in x:
        if "docs/" in n or "mutation-records" in n or n.endswith((".pyc", ".pyo")) or "__pycache__" in n: print("   MUST NOT BE THERE", n); wrong += 1
print("differences in contents or names:", wrong)
