"""The changed lines of a commit, each only around what changed (the documents have lines of thousands of letters).

    python -I worddiff.py REPO OLD NEW FILE ...
"""
import difflib, re, subprocess, sys
repo, old, new, *files = sys.argv[1:]
def show(rev, f):
    return subprocess.run(["git", "-C", repo, "show", f"{rev}:{f}"], capture_output=True, text=True).stdout.splitlines()
def words(s): return re.findall(r"\s+|[^\s]+", s)
for f in files:
    a, b = show(old, f), show(new, f)
    print(f"\n######## {f}")
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag == "equal": continue
        if tag == "replace" and i2 - i1 == j2 - j1:
            for i, j in zip(range(i1, i2), range(j1, j2)):
                x, y = words(a[i]), words(b[j])
                print(f"\n--- line {i+1} -> {j+1}")
                for t, p1, p2, q1, q2 in difflib.SequenceMatcher(None, x, y, autojunk=False).get_opcodes():
                    if t == "equal": continue
                    print(f"   …{''.join(x[max(0,p1-14):p1])}[-{''.join(x[p1:p2])}-]{{+{''.join(y[q1:q2])}+}}{''.join(x[p2:p2+8])}…")
        else:
            print(f"\n--- {tag} lines {i1+1}-{i2} -> {j1+1}-{j2}")
            for l in a[i1:i2]: print("   - " + l[:1500])
            for l in b[j1:j2]: print("   + " + l[:3000])
