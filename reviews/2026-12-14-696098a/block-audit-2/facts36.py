"""Audit helper: recompute what block item 3.6 expects (my own code)."""
import ast, subprocess, sys
from pathlib import Path
R = Path(sys.argv[1])

def git(*args, binary=False):
    done = subprocess.run(["git", "-C", str(R), *args], capture_output=True)
    if done.returncode:
        raise SystemExit(f"git {' '.join(args)}: {done.stderr.decode()}")
    return done.stdout if binary else done.stdout.decode()

def entries(source: str):
    """The list, read from the source without running it."""
    tree = ast.parse(source)
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "MUTATIONS" for t in node.targets):
            out = []
            for call in node.value.elts:
                assert isinstance(call, ast.Call) and call.func.id == "Mutation" and not call.keywords and len(call.args) == 4
                out.append(tuple(ast.literal_eval(a) for a in call.args))
            return out
    raise SystemExit("no MUTATIONS")

def stripped(source: str):
    tree = ast.parse(source)
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            body = node.body
            if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant) and isinstance(body[0].value.value, str):
                node.body = body[1:] or [ast.Pass()]
    return ast.dump(tree)

def files(commit, top):
    return sorted(git("ls-tree", "-r", "--name-only", commit, "--", top).split())

head = "HEAD"
E = entries(git("show", f"{head}:tests/mutation_check.py"))
print("entries:", len(E))
names = [e[0] for e in E]
print("names distinct:", len(set(names)) == len(names))
bad = []
for i, (name, file, old, new) in enumerate(E, 1):
    text = git("show", f"{head}:src/pytest_waves/{file}")
    if text.count(old) != 1:
        bad.append((i, name, text.count(old)))
print("entries that do not apply exactly once:", bad)
print("old == new for some entry:", [i for i, e in enumerate(E, 1) if e[2] == e[3]])
inside = [(i, j) for i, a in enumerate(names, 1) for j, b in enumerate(names, 1) if i != j and a in b]
print("name part of another (i in j):", inside)
for i, j in inside:
    print("   ", i, repr(names[i-1])); print("   ", j, repr(names[j-1]), "prefix" if names[j-1].startswith(names[i-1]) else "not a prefix")
print("files of src at HEAD:", files(head, "src"))
for other in sys.argv[2:]:
    print("=== against", other)
    a, b = files(other, "src"), files(head, "src")
    print("  src files the same:", a == b, "" if a == b else (sorted(set(a) ^ set(b))))
    for f in sorted(set(a) & set(b)):
        x, y = git("show", f"{other}:{f}"), git("show", f"{head}:{f}")
        if f.endswith(".py"):
            same_tree = stripped(x) == stripped(y)
            print(f"  {f}: text {'same' if x == y else 'differs'}; tree without docstrings {'same' if same_tree else 'DIFFERS'}; tree with docstrings {'same' if ast.dump(ast.parse(x)) == ast.dump(ast.parse(y)) else 'differs'}")
        else:
            print(f"  {f}: {'same' if x == y else 'DIFFERS'} (no Python file)")
    O = entries(git("show", f"{other}:tests/mutation_check.py"))
    on, nn = {e[0]: e for e in O}, {e[0]: e for e in E}
    print("  entries then:", len(O), "now:", len(E))
    print("  new:", [(names.index(n) + 1, n) for n in nn if n not in on])
    print("  gone:", [n for n in on if n not in nn])
    print("  changed (same name, other file or texts):", [(names.index(n) + 1, n) for n in nn if n in on and nn[n] != on[n]])
    ot = {e[1:]: e[0] for e in O}
    print("  renamed (same file and texts, other name):", [(names.index(e[0]) + 1, ot[e[1:]], e[0]) for e in E if e[1:] in ot and ot[e[1:]] != e[0]])
    print("  order of the common entries the same:", [n for n in [e[0] for e in O] if n in nn] == [n for n in names if n in on])
    ta, tb = files(other, "tests"), files(head, "tests")
    diff = [f for f in sorted(set(ta) | set(tb)) if f not in ta or f not in tb or git("show", f"{other}:{f}") != git("show", f"{head}:{f}")]
    print("  files of tests/ that differ:", diff)
