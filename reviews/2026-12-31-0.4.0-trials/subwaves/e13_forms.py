"""e13: what each way to write an entry with braces gives, from a TOML file and from an ini file.

Every run has one test in the wave z, which stands last, and prints the plan: the waves, or the error.
Usage: python e13_forms.py PYTHON SRC
"""
from __future__ import annotations

import concurrent.futures
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import scen

SRC = scen.start(*sys.argv[1:3])
# (what it is, the list in TOML, the value in an ini file; None: cannot be written there)
CASES = [
    ("the form", '["web/{login, pages}", "z"]', "web/{login, pages} z"),
    ("no space after the comma", '["web/{login,pages}", "z"]', "web/{login,pages} z"),
    ("white space inside the braces", '["web/{ login , pages }", "z"]', "web/{ login , pages } z"),
    ("in quotes in the ini file", None, '"web/{login, pages}" z'),
    ("a list that is split inside the braces, after a comma", '["web/{login,", "pages}", "z"]', None),
    ("the same, before a comma", '["web/{login", ", pages}", "z"]', None),
    ("the same, after the opening brace", '["web/{", "login, pages}", "z"]', None),
    ("the same, before the closing brace", '["web/{login, pages", "}", "z"]', None),
    ("the same, between two names without a comma", '["web/{login", "pages}", "z"]', None),
    ("the same, inside a name", '["web/{log", "in, pages}", "z"]', None),
    ("a list that is split between the slash and the brace", '["web/", "{login, pages}", "z"]', None),
    ("a string over several lines", '["""\n  web/{\n    login,\n    pages,\n  }\n""", "z"]', "\n  web/{\n    login,\n    pages,\n  }\n  z"),
    ("a space in the name of the wave", '["my web/{login, pages}", "z"]', "my web/{login, pages} z"),
    ("a space before the slash", '["web /{login, pages}", "z"]', "web /{login, pages} z"),
    ("a space after the slash", '["web/ {login, pages}", "z"]', "web/ {login, pages} z"),
    ("a space before the name", '[" web/{login, pages}", "z"]', None),
    ("a space after the brace", '["web/{login, pages} ", "z"]', None),
    ("a brace that is not closed", '["web/{login, pages", "z"]', "web/{login, pages z"),
    ("a brace that is not closed, a second divided wave after it", '["web/{login, pages", "api/{x, y}", "z"]', "web/{login, pages api/{x, y} z"),
    ("a brace that is not opened", '["web/login, pages}", "z"]', "web/login, pages} z"),
    ("empty braces", '["web/{}", "z"]', "web/{} z"),
    ("white space alone in the braces", '["web/{ }", "z"]', "web/{ } z"),
    ("a comma alone in the braces", '["web/{,}", "z"]', "web/{,} z"),
    ("an empty name between commas", '["web/{login,, pages}", "z"]', "web/{login,, pages} z"),
    ("an empty name at the start", '["web/{, login}", "z"]', "web/{, login} z"),
    ("a comma after the last name", '["web/{login, pages,}", "z"]', "web/{login, pages,} z"),
    ("two commas after the last name", '["web/{login, pages,,}", "z"]', "web/{login, pages,,} z"),
    ("one subwave", '["web/{login}", "z"]', "web/{login} z"),
    ("no slash before the brace", '["web{login, pages}", "z"]', "web{login, pages} z"),
    ("no name before the slash", '["/{login, pages}", "z"]', "/{login, pages} z"),
    ("no name and no slash", '["{login, pages}", "z"]', "{login, pages} z"),
    ("text after the brace", '["web/{login, pages}x", "z"]', "web/{login, pages}x z"),
    ("a slash after the brace", '["web/{login, pages}/x", "z"]', "web/{login, pages}/x z"),
    ("two braces in one entry", '["web/{login}{pages}", "z"]', "web/{login}{pages} z"),
    ("nested braces", '["web/{login, pages/{a, b}}", "z"]', "web/{login, pages/{a, b}} z"),
    ("a slash in a subwave", '["web/{login, pages/a}", "z"]', "web/{login, pages/a} z"),
    ("a slash in the name of the divided wave", '["a/web/{login}", "z"]', "a/web/{login} z"),
    ("a space in the name of a subwave", '["web/{login pages}", "z"]', "web/{login pages} z"),
    ("a wave of its own that is one of the subwaves", '["web/{login}", "web/login", "z"]', "web/{login} web/login z"),
    ("a wave of its own that reads like a subwave, before the divided wave", '["web/extra", "web/{login}", "z"]', "web/extra web/{login} z"),
    ("a wave of its own with a slash after the name of the divided wave", '["web/", "web/{login}", "z"]', "web/ web/{login} z"),
    ("a comma in the name of a wave that is not divided, as today", '["a,b", "z"]', "a,b z"),
    ("a comma after a wave that is not divided, as today", '["a,", "z"]', "a, z"),
    ("braces in waves_continue_on_failure", ('["web/{login, pages}", "z"]', '["web/{login, pages}"]'), ("web/{login, pages} z", "web/{login, pages}")),
]


def run(kind: str, value: object) -> str:
    if value is None:
        return "-"
    value, continuing = value if isinstance(value, tuple) else (value, None)
    more = f"waves_continue_on_failure = {continuing}\n" if continuing else ""
    with tempfile.TemporaryDirectory() as name:
        directory = Path(name)
        (directory / "test_z.py").write_text("def test_one(): pass\n")
        if kind == "toml":
            (directory / "pyproject.toml").write_text(f'[tool.pytest]\nwaves_default = "z"\nwaves = {value}\n{more}')
        else:
            (directory / "pytest.ini").write_text(f"[pytest]\nwaves_default = z\nwaves = {value}\n{more}")
        env = dict(os.environ, PYTHONPATH=SRC, PYTHONDONTWRITEBYTECODE="1")
        env.pop("PYTEST_ADDOPTS", None)
        command = [scen.PYTHON, "-m", "pytest", "-p", "no:cacheprovider", "--waves-plan"]
        done = subprocess.run(command, cwd=directory, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=60)
    lines = [line.rstrip() for line in done.stdout.splitlines()]
    errors = [line for line in lines if line.startswith(("ERROR", "INTERNALERROR"))]
    waves = [line.strip() for line in lines if re.match(r"wave |  subwave ", line)]
    return f"exit {done.returncode}: " + (errors[0][:300] if errors else " | ".join(waves))


with concurrent.futures.ThreadPoolExecutor(8) as pool:
    runs = [(title, pool.submit(run, "toml", toml), pool.submit(run, "ini", ini)) for title, toml, ini in CASES]
    for title, toml, ini in runs:
        print("##", title)
        if toml.result() == ini.result():
            print("   both:", toml.result())
        else:
            print("   TOML:", toml.result())
            print("   ini: ", ini.result())
