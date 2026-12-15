"""Unit-level checks of tests/mutation_part.py at ea6c291 (imported from my clone, unchanged). Starts no part and no test."""
import importlib.util, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path

P = Path("$SP/rea6/P")
spec = importlib.util.spec_from_file_location("mutation_part", P / "repo/tests/mutation_part.py")
mp = importlib.util.module_from_spec(spec); spec.loader.exec_module(mp)

print("== _runs_a_script")
cases = [
    (["python", "tests/mutation_check.py"], True),
    (["/x/env/bin/python3.15", "/abs/tests/mutation_part.py", "R", "--state", "x"], True),
    (["python", "-B", "tests/mutation_check.py"], True),
    (["python", "-u", "-X", "dev", "-W", "error", "tests/mutation_check.py"], True),
    (["python", "-Xdev", "-Werror", "tests/mutation_part.py"], True),
    (["python", "-OO", "tests/mutation_check.py"], True),
    (["python", "--", "tests/mutation_check.py"], True),
    (["python", "--check-hash-based-pycs", "always", "tests/mutation_check.py"], True),
    (["python", "-uc", "import x", "tests/mutation_check.py"], False),
    (["python", "-m", "mutation_part"], False),
    (["python", "-", "tests/mutation_check.py"], False),
    (["python", "tests/mutation_records.py", "tests/mutation_check.py"], False),
    (["python3.15t", "tests/mutation_check.py"], None),
    (["python3.15d", "tests/mutation_check.py"], None),
    (["python3-dbg", "tests/mutation_check.py"], None),
    (["pypy3", "tests/mutation_check.py"], None),
    (["/usr/bin/env", "python", "tests/mutation_check.py"], None),
    (["python", "-E", "-s", "-I", "tests/mutation_check.py"], True),
    (["python", "-i", "tests/mutation_check.py"], True),
    (["python", "-q", "-X", "importtime", "tests/mutation_check.py"], True),
    (["python", "-W", "ignore", "-c", "pass"], False),
    (["python", "-Wc", "tests/mutation_check.py"], True),   # -W with argument "c": the script follows
    (["python", "-bb", "tests/mutation_check.py"], True),
    (["python", "-P", "tests/mutation_check.py"], True),
    (["python", "-R", "tests/mutation_check.py"], True),
    (["python", "-x", "tests/mutation_check.py"], True),
    (["python", "--help"], False),
    (["python", "-h", "tests/mutation_check.py"], True),
    (["python", "-V", "tests/mutation_check.py"], True),
    (["python", "-J", "tests/mutation_check.py"], None),   # not an option of 3.15
    (["python", "-Xfrozen_modules=off", "tests/mutation_check.py"], True),
    (["python", "-X", "tests/mutation_check.py"], None),  # -X eats the script name: then nothing follows
    (["python", "tests/mutation_check.py.bak"], False),
    (["python", "tests/mutation_check.pyc"], False),
    (["Python", "tests/mutation_check.py"], None),
    (["python3.15", "tests/mutation_check.py"], True),
    (["python2", "tests/mutation_check.py"], True),
    (["python.exe", "tests/mutation_check.py"], None),
]
for args, want in cases:
    got = mp._runs_a_script(args)
    note = "" if want is None else ("" if got == want else "   <-- differs from what I expected")
    print(f"  {got!s:5} {args}{note}")

print("== _arguments: characters")
for argv in (
    ["R", "--state", "a\nb"], ["R", "--state", "a\x85b"], ["R", "--state", "a b"], ["R", "--state", "a b"],
    ["R X", "--state", "x"], ["R", "--", "a b"], ["R", "--", "a\x1bb"], ["R", "--", "a\x7fb"],
    ["R", "--", "\udcff"], ["R", "--state", "x", "y"], ["R", "--state", ""], ["R", "--start-anyway", "--state", "x"],
    ["R", "--nice", "-10", "--state", "x"], ["R", "--", "--state", "x"],
):
    try:
        print(f"  {ascii(argv)} -> {ascii(mp._arguments(argv))}")
    except ValueError as error:
        print(f"  {ascii(argv)} -> ValueError: {error}")

print("== _plain")
for text in ("a\nb", "a\rb", "a\x85b", "a b", "a b", "a\x0bb", "a\x0cb", "a\x1cb", "a\x1db", "a\x1eb", "a\tb", "a\x1bb"):
    print(f"  {ascii(text)} -> {ascii(mp._plain(text))}  splitlines: {len(mp._plain(text).splitlines())}")

print("== _record_refused")
base = P / "unit-tmp"; shutil.rmtree(base, ignore_errors=True); base.mkdir()
(base / "afile").write_text("x")
(base / "adir").mkdir()
(base / "link-to-tmp").symlink_to("/tmp")
(base / "link-to-devnull").symlink_to("/dev/null")
os.mkfifo(base / "fifo")
for record in (
    Path("/tmp/x.txt"), Path("/tmp"), Path("/var/tmp/x.txt"), base / "link-to-tmp" / "x.txt", base / "link-to-devnull",
    Path("/dev/null"), Path("/dev/full"), Path("/dev/shm/x.txt"), base / "adir", base / "afile" / "x.txt",
    base / "fifo", base / "new" / "deeper" / "x.txt", Path("/proc/sys/kernel/hostname"), Path("/sys/kernel/mm/ksm/run"),
    Path("relative.txt"), Path("/tmpfoo/x.txt"),
):
    print(f"  {str(record).replace(str(base), 'BASE'):55} -> {mp._record_refused(record, Path('/tmp')) or 'accepted'}")
print("  with temporary /var/tmp:", mp._record_refused(Path("/var/tmp/x"), Path("/var/tmp")) or "accepted")

print("== _hindrances: a directory with a newline in its name")
state = mp.State(True, [], ["/tmp/evil\nname"], [], "", [])
for reason in mp._hindrances(state):
    print("  ", ascii(reason))
state = mp.State(None, [], [], [], "", ["git status --porcelain --untracked-files=all: `git status` wrote to its error output: \x1b[31mred"])
for reason in mp._hindrances(state):
    print("  ", ascii(reason))

print("== _hidden in scratch repositories")
def git(repo, *args, **kw):
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, check=kw.get("check", True))
def hidden_in(repo):
    old = mp.REPO; mp.REPO = repo
    try:
        t = time.perf_counter(); result = mp._hidden(); took = time.perf_counter() - t
        status = mp._command("git", "status", "--porcelain", "--untracked-files=all", errors_matter=True)
        return result, status, took
    finally:
        mp.REPO = old
def fresh(name):
    repo = base / name; repo.mkdir()
    git(repo, "init", "-q"); git(repo, "config", "user.name", "t"); git(repo, "config", "user.email", "t@invalid")
    (repo / ".gitignore").write_text("__pycache__/\n*.egg-info/\n.venv/\n")
    (repo / "src").mkdir(); (repo / "src" / "a.py").write_text("x = 1\n")
    git(repo, "add", "-A"); git(repo, "commit", "-qm", "c")
    return repo
r = fresh("clean"); print("  clean:", hidden_in(r))
r = fresh("assume"); git(r, "update-index", "--assume-unchanged", "src/a.py"); (r / "src/a.py").write_text("x = 2\n"); print("  assume-unchanged:", hidden_in(r))
r = fresh("skip"); git(r, "update-index", "--skip-worktree", "src/a.py"); (r / "src/a.py").write_text("x = 2\n"); print("  skip-worktree:", hidden_in(r))
r = fresh("exclude"); (r / ".git/info/exclude").write_text("stray.py\n"); (r / "src/stray.py").write_text("y\n"); print("  info/exclude:", hidden_in(r))
r = fresh("untracked-gitignore"); (r / "src/.gitignore").write_text("*\n"); (r / "src/stray.py").write_text("y\n"); print("  an untracked .gitignore that ignores itself:", hidden_in(r))
r = fresh("ignored-by-tracked"); (r / "src/thing.egg-info").mkdir(); (r / "src/thing.egg-info/x").write_text(""); print("  ignored by the tracked .gitignore:", hidden_in(r))
r = fresh("nested-repo"); (r / "src/inner").mkdir(); git(r / "src/inner", "init", "-q"); (r / "src/inner/z.py").write_text(""); print("  an untracked nested repository:", hidden_in(r))
r = fresh("venv"); shutil.copytree(P.parent.parent / "x39/venv", r / ".venv", symlinks=True)
n = sum(len(files) for _, _, files in os.walk(r / ".venv"))
print(f"  a .venv with {n} files (ignored by .gitignore): hidden {hidden_in(r)[0][0]!r}, {hidden_in(r)[2]:.2f} s for _hidden")
r2 = fresh("venv-plain")
print(f"  the same without it: {hidden_in(r2)[2]:.2f} s for _hidden")
env_index = base / "other-index"
r = fresh("git-env"); (r / "src/a.py").write_text("x = 3\n")
os.environ["GIT_INDEX_FILE"] = str(env_index)
old = mp.REPO; mp.REPO = r
print("  GIT_INDEX_FILE set to an empty index, tree changed:", mp._command("git", "status", "--porcelain", "--untracked-files=all", errors_matter=True))
del os.environ["GIT_INDEX_FILE"]
os.environ["GIT_DIR"] = str(base / "clean" / ".git"); os.environ["GIT_WORK_TREE"] = str(base / "clean")
print("  GIT_DIR and GIT_WORK_TREE of a clean repository, cwd a changed one:", mp._command("git", "status", "--porcelain", "--untracked-files=all", errors_matter=True), mp._command("git", "rev-parse", "HEAD")[0][:12])
del os.environ["GIT_DIR"], os.environ["GIT_WORK_TREE"]
mp.REPO = old
shutil.rmtree(base)

print("== _run: a few more")
S = mp.Sample
def s(clock, wall=None, load=1.0, stalled=10.0, memory=8000, kills=0, space=4000, files=()):
    return S(clock if wall is None else wall, clock, load, stalled, memory, kills, space, tuple(files))
B = 1_000_000.0
for name, samples, resumed in (
    ("one sample", [s(B)], []),
    ("stalled known then not", [s(B), s(B + 10, stalled=None)], []),
    ("a resumed moment exactly 1.0 s before", [s(B + 1.0), s(B + 5)], [B]),
    ("a resumed moment inside the run, not at its start", [s(B), s(B + 30), s(B + 40)], [B + 30]),
):
    print(f"  {name}: {mp._run(samples, resumed)}")
print("== _directories with a hidden directory")
base = P / "unit-tmp2"; shutil.rmtree(base, ignore_errors=True)
(base / ".hidden" / "control").mkdir(parents=True); (base / "tmpa" / "control").mkdir(parents=True); (base / "nl\nx" / "control").mkdir(parents=True)
print("  ", [ascii(x.replace(str(base), "BASE")) for x in mp._directories(base)])
shutil.rmtree(base)
