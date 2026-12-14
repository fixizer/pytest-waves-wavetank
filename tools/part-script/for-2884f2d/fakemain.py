"""fakemain.py TEMPORARY RECORD ARGUMENT ...: call main() of the unchanged tests/mutation_part.py of my clone with another
directory as "the temporary directory" (tempfile.tempdir), so that files of the eight names can be put there and above it."""
import importlib.util, sys, tempfile
from pathlib import Path
P = Path("$SP/r288/P")
tempfile.tempdir = sys.argv[1]
spec = importlib.util.spec_from_file_location("mutation_part", P / "repo/tests/mutation_part.py")
mp = importlib.util.module_from_spec(spec); sys.modules["mutation_part"] = mp; spec.loader.exec_module(mp)
sys.exit(mp.main(["mutation_part.py", *sys.argv[2:]]))
