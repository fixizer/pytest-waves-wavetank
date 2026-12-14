"""Run extra mutations (not in the list) given in a JSON file: [{"name","file","old","new"}, ...], after one control run.

Usage: python run_extra.py REVIEW_CLONE EXTRA.json
"""
import json
import sys
from pathlib import Path

clone = Path(sys.argv[1]).resolve()
extra = json.loads(Path(sys.argv[2]).read_text())
sys.path.insert(0, str(clone / "tests"))
import mutation_check as mc  # noqa: E402

mc.MUTATIONS = [mc.Mutation(e["name"], e["file"], e["old"], e["new"]) for e in extra]
sys.exit(mc.main(["mutation_check.py"]))
