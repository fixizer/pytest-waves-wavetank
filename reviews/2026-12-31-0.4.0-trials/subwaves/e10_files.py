"""e10: the form "web/{login, pages, logout}" from every kind of configuration file, on one line and over several, and with -o.

Install, then the subwaves login, pages (two modules, which may run side by side) and logout of the wave web, then cleanup.

Usage: python e10_files.py PYTHON SRC
"""
from __future__ import annotations

import concurrent.futures
import sys

import scen

SRC = scen.start(*sys.argv[1:3])
PROJECT = scen.WORK / "e10"
MODULE = "import pytest\nfrom scenlib import step\npytestmark = pytest.mark.wave({wave!r})\ndef test_{name}(): step({name!r})\n"
PAGES = "from scenlib import step\ndef test_{one}(): step({name!r}, 0.2)\ndef test_{two}(): step('{name}2', 0.2)\n"
TESTS = {f"tests/test_{name}.py": MODULE.format(name=name, wave=wave)
         for name, wave in {"install": "install", "login": "web/login", "logout": "web/logout", "cleanup": "cleanup"}.items()}
TESTS["tests/test_orders.py"] = PAGES.format(name="orders", one="list", two="detail")  # without a marker: waves_default
TESTS["tests/test_reports.py"] = PAGES.format(name="reports", one="daily", two="monthly")

TOML = '''[{table}]
waves = [
    "install",
    "web/{{login, pages, logout}}",
    "cleanup",
]
waves_default = "web/pages"
waves_continue_on_failure = {toml}
'''
FILES = {
    "pyproject.toml [tool.pytest]": ("pyproject.toml", TOML.replace("{table}", "tool.pytest")),
    "pytest.toml [pytest]": ("pytest.toml", TOML.replace("{table}", "pytest")),
    "pyproject.toml [tool.pytest.ini_options]": ("pyproject.toml", TOML.replace("{table}", "tool.pytest.ini_options")),
    "pyproject.toml [tool.pytest.ini_options], the setting as one string": ("pyproject.toml", '''[tool.pytest.ini_options]
waves = "install web/{{login, pages, logout}} cleanup"
waves_default = "web/pages"
waves_continue_on_failure = {toml}
'''),
    "pytest.ini, one wave on each line": ("pytest.ini", '''[pytest]
waves =
    install
    web/{{login, pages, logout}}
    cleanup
waves_default = web/pages
waves_continue_on_failure = {ini}
'''),
    "tox.ini, on one line": ("tox.ini", '''[pytest]
waves = install web/{{login, pages, logout}} cleanup
waves_default = web/pages
waves_continue_on_failure = {ini}
'''),
    "setup.cfg, on one line": ("setup.cfg", '''[tool:pytest]
waves = install web/{{login, pages, logout}} cleanup
waves_default = web/pages
waves_continue_on_failure = {ini}
'''),
    "pyproject.toml, one entry over several lines, a comma after the last subwave": ("pyproject.toml", '''[tool.pytest]
waves = [
    "install",
    """web/{{
        login,
        pages,
        logout,
    }}""",
    "cleanup",
]
waves_default = "web/pages"
waves_continue_on_failure = {toml}
'''),
    "pytest.ini, one entry over several lines, a comma after the last subwave": ("pytest.ini", '''[pytest]
waves =
    install
    web/{{
        login,
        pages,
        logout,
    }}
    cleanup
waves_default = web/pages
waves_continue_on_failure = {ini}
'''),
    "-o, over a pyproject.toml with other waves": ("pyproject.toml", '''[tool.pytest]
waves = ["other"]
waves_default = "web/pages"
waves_continue_on_failure = {toml}
'''),
}


def files(config: str, continue_on_failure: list[str]) -> dict[str, str]:
    name, text = FILES[config]
    return TESTS | {name: text.format(toml=repr(continue_on_failure).replace("'", '"'), ini=" ".join(continue_on_failure))}


def trial(number: int, config: str) -> tuple[list[str], list[tuple]]:
    """The plan and four runs from one configuration file: the lines to print, and what the runs gave."""
    project = PROJECT / str(number)
    option = ["-o", "waves=install web/{login, pages, logout} cleanup"] if config.startswith("-o") else []
    scen.make(project, files(config, []))
    plan = scen.run(project, ["--waves-plan", *option], src=SRC)
    lines = [f"## {config}", "   plan: " + " | ".join(line for line in plan["out"].splitlines() if line.startswith(("wave", "  subwave", "ERROR")))]
    results = []
    for title, continue_on_failure, fail in (
        ("login fails, web continues", ["web"], "login"),
        ("a page fails, web/pages continues", ["web/pages"], "orders"),
    ):
        scen.make(project, files(config, continue_on_failure))
        for mode, args in (("seq", []), ("-n 2", ["-n", "2"])):
            result = scen.run(project, [*args, *option], fail=fail, src=SRC)
            results.append((result["exit"], result["outcomes"], result["reasons"], result["attributes"]))
            if mode == "seq":
                lines.append(f"   {title}: exit {result['exit']}: {scen.outcome_line(result)}")
                lines += [f"      {reason}" for reason in sorted(set(filter(None, result["reasons"].values())))]
        lines.append(f"      the same with -n 2: {results[-1] == results[-2]}")
    return lines, results


if __name__ == "__main__":
    with concurrent.futures.ThreadPoolExecutor(6) as pool:
        trials = list(pool.map(trial, range(len(FILES)), FILES))
    for lines, results in trials:
        print(*lines, f"   the same as with the first configuration file: {results == trials[0][1]}", sep="\n")
