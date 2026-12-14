"""Run extra mutations (not in the list) against chosen test files only, after one control run.

Usage: python run_extra_narrow.py REVIEW_CLONE EXTRA.json TESTFILE [TESTFILE ...]
A survivor here must be run again on the full suite (run_extra.py) before it counts.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

clone = Path(sys.argv[1]).resolve()
extra = json.loads(Path(sys.argv[2]).read_text())
targets = sys.argv[3:]
sys.path.insert(0, str(clone / "tests"))
import mutation_check as mc  # noqa: E402


def _run_tests(source):
    command = [sys.executable, "-m", "pytest", "--no-waves", "-q", "-p", "no:cacheprovider", "--tb=no", "-rfE"]
    done = subprocess.run(
        [*command, *[str(mc.REPO / "tests" / t) for t in targets]], cwd=mc.REPO, env=mc._environment(source),
        capture_output=True, text=True,
    )
    failed = re.findall(r"^(?:FAILED|ERROR) (.+?)(?: - .*)?$", done.stdout, flags=re.M)
    return done.returncode, failed, done.stdout + done.stderr


mc._run_tests = _run_tests
mc.MUTATIONS = [mc.Mutation(e["name"], e["file"], e["old"], e["new"]) for e in extra]
sys.exit(mc.main(["mutation_check.py"]))
