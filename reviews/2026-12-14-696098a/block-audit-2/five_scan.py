"""Run two test files against copies of src/ with one entry applied; print the failing tests (audit helper)."""
import importlib.util, os, re, shutil, subprocess, sys
from pathlib import Path
A = Path(sys.argv[1]); R = A / "repo"
spec = importlib.util.spec_from_file_location("mc", R / "tests/mutation_check.py")
mc = importlib.util.module_from_spec(spec); sys.modules["mc"] = mc; spec.loader.exec_module(mc)
FIVE = ("test_two_services_whose_only_configuration_file_is_in_the_first_are_a_configuration_error[",
        "test_file_that_lf_skips_counts[", "test_registration.py::test_plugin_can_be_blocked_by_its_name")
for number in map(int, sys.argv[2:]):
    m = mc.MUTATIONS[number - 1]
    copy = A / "work" / f"src-{number}"
    shutil.rmtree(copy, ignore_errors=True)
    shutil.copytree(R / "src", copy, ignore=shutil.ignore_patterns("*.egg-info", "__pycache__"))
    module = copy / "pytest_waves" / m.file
    text = module.read_text(encoding="utf-8")
    assert text.count(m.old) == 1, number
    module.write_text(text.replace(m.old, m.new), encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if k != "CI"}
    env.update(PYTHONPATH=str(copy), PYTHONDONTWRITEBYTECODE="1", TMPDIR=str(A / "tmp"))
    done = subprocess.run([sys.executable, "-m", "pytest", "--no-waves", "-q", "-p", "no:cacheprovider", "--tb=no", "-rfE",
                           "tests/test_node_ids.py", "tests/test_registration.py"], cwd=R, env=env, capture_output=True, text=True)
    failed = re.findall(r"^(?:FAILED|ERROR) (.+?)(?: - .*)?$", done.stdout, flags=re.M)
    only = bool(failed) and all(any(f in t for f in FIVE) for t in failed)
    print(f"{number} rc={done.returncode} failed={len(failed)} only-among-the-five={only} :: {m.name}")
    for t in failed[:8]:
        print("      ", t)
    sys.stdout.flush()
    shutil.rmtree(copy)
