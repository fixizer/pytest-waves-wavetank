"""Whether separate waves can do what a divided wave does: after a failed login, pages is skipped and cleanup runs.

separate_waves.py SRC PROTOTYPE WORK: SRC is src/ of 0.3.0, PROTOTYPE that of the prototype with subwaves.  Runs a project with
the waves web-login, web-pages, web-logout and cleanup, in which login fails, with each of the 16 lists that
waves_continue_on_failure can have, and one with web/{login, pages, logout} and the list ["web"]."""
import itertools, os, pathlib, subprocess, sys

src, prototype, work = (pathlib.Path(p).resolve() for p in sys.argv[1:4])


def run(source, name, waves, continued, of):
    d = work / name
    d.mkdir(parents=True, exist_ok=True)
    (d / "pytest.toml").write_text(f"[pytest]\nwaves = {waves!r}\nwaves_continue_on_failure = {list(continued)!r}\n".replace("'", '"'))
    (d / "test_it.py").write_text("import pytest\n" + "".join(
        f"@pytest.mark.wave({of[step]!r})\ndef test_{step}(): assert {step != 'login'}\n" for step in of))
    env = {**os.environ, "PYTHONPATH": str(source), "PYTHONDONTWRITEBYTECODE": "1", "TMPDIR": str(work)}
    out = subprocess.run([sys.executable, "-m", "pytest", "-p", "no:cacheprovider", "-v", "--color=no"], cwd=d, env=env, capture_output=True, text=True).stdout
    return {step: next(word for word in ("PASSED", "FAILED", "SKIPPED") if any(f"::test_{step} " in line and word in line for line in out.splitlines())) for step in of}


steps = ("login", "pages", "logout", "cleanup")
apart = {step: "cleanup" if step == "cleanup" else f"web-{step}" for step in steps}
wanted, found = {"login": "FAILED", "pages": "SKIPPED", "logout": "SKIPPED", "cleanup": "PASSED"}, 0
for size in range(5):
    for continued in itertools.combinations(apart.values(), size):
        got = run(src, "apart-" + ("_".join(continued) or "none"), list(apart.values()), continued, apart)
        found += got == wanted
        print(f"{'WANTED' if got == wanted else '      '} {str(list(continued)):58} {' '.join(f'{step} {what}' for step, what in got.items())}")
divided = {step: "cleanup" if step == "cleanup" else f"web/{step}" for step in steps}
got = run(prototype, "divided", ["web/{login, pages, logout}", "cleanup"], ["web"], divided)
print(f"{'WANTED' if got == wanted else '      '} {'divided, with web in the list':58} {' '.join(f'{step} {what}' for step, what in got.items())}")
print(f"of the 16 lists for separate waves, {found} give what is wanted")
