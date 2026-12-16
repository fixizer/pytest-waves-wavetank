"""Unit-level checks of tests/mutation_part.py at e8d91e0 (imported from my clone, unchanged). Starts no part and no test.
Scratch repositories and files go below r32/P/unit-tmp (not /tmp)."""
import importlib.util, os, select, shutil, socket, stat, subprocess, sys, threading, time
from pathlib import Path

P = Path("$SP/r32/P")
spec = importlib.util.spec_from_file_location("mutation_part", P / "repo/tests/mutation_part.py")
mp = importlib.util.module_from_spec(spec); spec.loader.exec_module(mp)
only = set(sys.argv[1:])
def part(name):
    return not only or name in only

if part("runs"):
    print("== _runs_a_script")
    cases = [
        (["python", "tests/mutation_check.py"], True),
        (["python3.15t", "tests/mutation_check.py"], True),
        (["python3.15d", "tests/mutation_part.py"], True),
        (["python3.15td", "docs/design/part_trials.py", "standin", "5"], True),
        (["/x/python", "-B", "docs/design/part_trials.py", "narrow", "3"], True),
        (["python", "-I", "-B", "/abs/docs/design/part_trials.py"], True),
        (["python", "docs/design/part_trials.pyc"], False),
        (["python", "-m", "part_trials"], False),
        (["python3-dbg", "tests/mutation_check.py"], False),
        (["pythonw", "tests/mutation_check.py"], False),
        (["python3.15-config", "tests/mutation_check.py"], False),
        (["python3.15.2", "tests/mutation_check.py"], True),
        (["python", "-X", "importtime", "-W", "ignore", "tests/mutation_part.py"], True),
        (["python", "-WX", "tests/mutation_part.py"], True),
        (["python", "-bX", "dev", "tests/mutation_part.py"], True),
        (["python", "-u", "-", "tests/mutation_part.py"], False),
        (["python", "--check-hash-based-pycs", "never", "tests/mutation_part.py"], True),
        (["python", "--help-env", "tests/mutation_part.py"], True),
        (["python", "-P", "-S", "docs/design/part_trials.py"], True),
    ]
    for args, want in cases:
        got = mp._runs_a_script(args)
        print(f"  {got!s:5} {args}" + ("" if got == want else "   <-- differs from what I expected"))

if part("arguments"):
    print("== _arguments: characters")
    for argv in (["R", "--state", "a\x85b"], ["R", "--state", "a b"], ["R", "--state", "a b"],
                 ["R", "--", "a\x1bb"], ["R", "--", "\udcff"], ["R", "--", "a​b"], ["R", "--", "a﻿b"],
                 ["R", "--", "a\u0080b"], ["R", "--", "a\u009fb"], ["R", "--", "a؜b"], ["R", "--", "a⁦b"]):
        try:
            print(f"  {ascii(argv)} -> {ascii(mp._arguments(argv))}")
        except ValueError as error:
            print(f"  {ascii(argv)} -> ValueError: {error}")
    print("== _plain and splitlines")
    for text in ("a\x80b", "a\x9fb", "a\u0085b", "a b", "a\x1cb", "\udcff"):
        plain = mp._plain(text)
        print(f"  {ascii(text)} -> {ascii(plain)}  splitlines: {len(plain.splitlines())}  utf-8: "
              f"{plain.encode('utf-8', 'replace')!r}")

if part("made"):
    print("== _made_by_python")
    for path in ("tests/__pycache__/", "__pycache__/", "tests/__pycache__", "tests/__pycache__/x.pyc", "a/__pycache__/b/c",
                 "src/pytest_waves.egg-info/", "src/pytest_waves.egg-info", "src/pytest_waves.egg-info.bak/",
                 "src/pytest_waves.egg-info/x", "pytest_waves.egg-info/", "x__pycache__/", "__pycache__x/",
                 "src/pytest_waves.egg-info/../../conftest.py"):
        print(f"  {mp._made_by_python(path)!s:5} {path}")

def git(repo, *args, check=True):
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, check=check)

base = P / "unit-tmp"
def fresh(name):
    repo = base / name
    shutil.rmtree(repo, ignore_errors=True); repo.mkdir(parents=True)
    git(repo, "init", "-q"); git(repo, "config", "user.name", "t"); git(repo, "config", "user.email", "t@invalid")
    shutil.copyfile(P / "repo/.gitignore", repo / ".gitignore")
    (repo / "src").mkdir(); (repo / "src" / "a.py").write_text("x = 1\n")
    (repo / "tests").mkdir(); (repo / "tests" / "test_a.py").write_text("def test(): pass\n")
    git(repo, "add", "-A"); git(repo, "commit", "-qm", "c")
    return repo
def hidden_in(repo):
    old = mp.REPO; mp.REPO = repo
    try:
        t = time.perf_counter(); result = mp._hidden(); took = time.perf_counter() - t
        status = mp._command(*mp.GIT, "status", "--porcelain", "--untracked-files=all", errors_matter=True)
        return result, status, took
    finally:
        mp.REPO = old

if part("hidden"):
    print("== _hidden in scratch repositories (the root .gitignore of the project)")
    r = fresh("pycache-file"); (r / "tests/__pycache__").write_text("x"); print("  a file named __pycache__:", hidden_in(r)[:2])
    r = fresh("pycache-dir"); (r / "tests/__pycache__").mkdir(); (r / "tests/__pycache__/conftest.py").write_text("x"); print("  tests/__pycache__/conftest.py:", hidden_in(r)[:2])
    r = fresh("pycache-link"); (r / "tests/__pycache__").symlink_to("/root"); print("  a symlink named __pycache__ to /root:", hidden_in(r)[:2])
    r = fresh("egg"); (r / "src/pytest_waves.egg-info").mkdir(); (r / "src/pytest_waves.egg-info/entry_points.txt").write_text("[pytest11]\nx = y\n"); print("  src/pytest_waves.egg-info/entry_points.txt:", hidden_in(r)[:2])
    r = fresh("eggbak"); (r / "src/pytest_waves.egg-info.bak").mkdir(); (r / "src/pytest_waves.egg-info.bak/x").write_text(""); print("  src/pytest_waves.egg-info.bak/x:", hidden_in(r)[:2])
    r = fresh("egglink"); (r / "src/pytest_waves.egg-info").symlink_to(r / "tests"); print("  a symlink src/pytest_waves.egg-info -> tests:", hidden_in(r)[:2])
    r = fresh("eggfile"); (r / "src/pytest_waves.egg-info").write_text(""); print("  a file src/pytest_waves.egg-info:", hidden_in(r)[:2])
    r = fresh("egg-root"); (r / "pytest_waves.egg-info").mkdir(); (r / "pytest_waves.egg-info/x").write_text(""); print("  pytest_waves.egg-info/ at the root:", hidden_in(r)[:2])
    r = fresh("untracked-gi"); (r / "tests/.gitignore").write_text("*\n"); (r / "tests/test_stray.py").write_text("y\n"); print("  tests/.gitignore with * and a stray test:", hidden_in(r)[:2])
    r = fresh("tool-cache"); (r / ".mypy_cache").mkdir(); (r / ".mypy_cache/.gitignore").write_text("*\n"); (r / ".mypy_cache/x").write_text(""); print("  .mypy_cache with its own .gitignore:", hidden_in(r)[:2])
    r = fresh("nested"); (r / "tests/inner").mkdir(); git(r / "tests/inner", "init", "-q"); (r / "tests/inner/test_z.py").write_text(""); print("  an untracked nested repository:", hidden_in(r)[:2])
    r = fresh("pycache-in-untracked"); (r / "foo/__pycache__").mkdir(parents=True); (r / "foo/__pycache__/x.pyc").write_text(""); print("  foo/__pycache__/x.pyc only:", hidden_in(r)[:2])
    r = fresh("global-excludes"); (r / "stray.py").write_text(""); git(r, "config", "core.excludesFile", str(base / "excl")); (base / "excl").write_text("stray.py\n"); print("  core.excludesFile hides stray.py:", hidden_in(r)[:2])
    r = fresh("big-untracked-ignored")
    for i in range(20000):
        d = r / "build" / f"d{i // 1000}"; d.mkdir(parents=True, exist_ok=True); (d / f"f{i}").write_text("")
    res = hidden_in(r); print(f"  20000 files in an ignored build/: hidden {res[0][0][:3]}..., {res[2]:.2f} s for _hidden")
    r = fresh("big-pycache")
    for i in range(20000):
        d = r / "tests" / f"p{i // 1000}" / "__pycache__"; d.mkdir(parents=True, exist_ok=True); (d / f"f{i}.pyc").write_text("")
    res = hidden_in(r); print(f"  20 directories with 1000 files each below __pycache__/: hidden {res[0]}, {res[2]:.2f} s for _hidden")
    r = fresh("big-untracked")
    for i in range(20000):
        d = r / "junk" / f"d{i // 1000}"; d.mkdir(parents=True, exist_ok=True); (d / f"f{i}").write_text("")
    t = time.perf_counter(); res = hidden_in(r); took = time.perf_counter() - t
    print(f"  20000 untracked files that git status lists: status lines {len(res[1][0].splitlines())}, {took:.2f} s for _hidden and status")
    shutil.rmtree(base, ignore_errors=True)

if part("hindrances"):
    print("== _hindrances with names that have control characters")
    s = mp.State(True, ["/x/a\nb/tox.ini"], ["/tmp/a\nb"], ["12 python a\nb"], "/x\ny", ["k\nv"], True, "")
    for reason in mp._hindrances(s):
        print("   ", ascii(reason))
