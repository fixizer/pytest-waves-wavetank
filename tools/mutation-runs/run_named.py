"""Run the entries of tests/mutation_check.py whose names are given exactly, after one control run.

Usage: python run_named.py REVIEW_CLONE NAME [NAME ...]
"""
import sys
from pathlib import Path

clone = Path(sys.argv[1]).resolve()
wanted = sys.argv[2:]
sys.path.insert(0, str(clone / "tests"))
import mutation_check as mc  # noqa: E402

by_name = {m.name: m for m in mc.MUTATIONS}
missing = [name for name in wanted if name not in by_name]
assert not missing, missing
mc.MUTATIONS = [by_name[name] for name in wanted]
sys.exit(mc.main(["mutation_check.py"]))
