import ast, importlib.util, sys
from pathlib import Path
R = Path(sys.argv[1])
spec = importlib.util.spec_from_file_location("mc", R / "tests/mutation_check.py")
mc = importlib.util.module_from_spec(spec); sys.modules["mc"] = mc; spec.loader.exec_module(mc)
spans = {}
for path in (R / "src/pytest_waves").glob("*.py"):
    text = path.read_text(encoding="utf-8")
    tree = ast.parse(text)
    found = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            b = node.body
            if b and isinstance(b[0], ast.Expr) and isinstance(b[0].value, ast.Constant) and isinstance(b[0].value.value, str):
                found.append((b[0].lineno, b[0].end_lineno, getattr(node, "name", "<module>")))
    spans[path.name] = (text, found)
for number, m in enumerate(mc.MUTATIONS, 1):
    text, found = spans[m.file]
    at = text.index(m.old)
    first = text.count("\n", 0, at) + 1
    last = first + m.old.count("\n") - (1 if m.old.endswith("\n") else 0)
    hits = [name for a, b, name in found if not (last < a or first > b)]
    if hits:
        print(number, m.file, f"lines {first}-{last}", "overlaps the docstring of", hits, "|", m.name[:90])
