"""Count how often each entry of MUTATIONS applies in src/ of a repository copy; no test is run."""
import sys, importlib.util
from pathlib import Path
repo = Path(sys.argv[1])
spec = importlib.util.spec_from_file_location("mutation_check", repo / "tests" / "mutation_check.py")
mod = importlib.util.module_from_spec(spec); sys.modules["mutation_check"] = mod; spec.loader.exec_module(mod)
M = mod.MUTATIONS
print("entries:", len(M))
bad = []
texts = {}
pos = []
for i, m in enumerate(M, 1):
    text = texts.setdefault(m.file, (repo / "src" / "pytest_waves" / m.file).read_text(encoding="utf-8"))
    n = text.count(m.old)
    if n != 1:
        bad.append((i, m.name, n))
    pos.append((i, m.file, text.find(m.old), m.name))
    if m.old == m.new:
        print("NO CHANGE", i, m.name)
    # new text must differ, and result must still be valid python?
print("entries that do not apply exactly once:", bad)
names = [m.name for m in M]
print("distinct names:", len(set(names)), "of", len(names))
import collections
dup = [n for n, c in collections.Counter(names).items() if c > 1]
print("duplicates:", dup)
contained = [(i + 1, a, j + 1, b) for i, a in enumerate(names) for j, b in enumerate(names) if i != j and a in b]
print("names contained in other names:", len(contained))
for i, a, j, b in contained:
    print(f"  {i} {a!r}\n      in {j} {b!r}")
for want in sys.argv[2:]:
    i = int(want)
    print(i, M[i - 1].file, repr(M[i - 1].name))
# file order and position order
files = []
for i, f, p, n in pos:
    if not files or files[-1] != f:
        files.append(f)
print("file sequence:", files)
# check order within a file: positions non-decreasing?
prev = {}
out_of_order = []
for i, f, p, n in pos:
    if f in prev and p < prev[f][1]:
        out_of_order.append((i, f, p, prev[f][0], prev[f][1], n))
    prev[f] = (i, p)
print("entries whose text stands before that of the previous entry of the same file:", len(out_of_order))
for o in out_of_order:
    print("  ", o)
# compile each mutated module
import ast
broken = []
for i, m in enumerate(M, 1):
    text = texts[m.file]
    if text.count(m.old) == 1:
        try:
            ast.parse(text.replace(m.old, m.new))
        except SyntaxError as e:
            broken.append((i, m.name, str(e)))
print("entries whose changed module does not parse:", broken)
same_ast = []
for i, m in enumerate(M, 1):
    text = texts[m.file]
    if text.count(m.old) == 1:
        if ast.dump(ast.parse(text)) == ast.dump(ast.parse(text.replace(m.old, m.new))):
            same_ast.append((i, m.name))
print("entries whose change leaves the syntax tree the same:", same_ast)
