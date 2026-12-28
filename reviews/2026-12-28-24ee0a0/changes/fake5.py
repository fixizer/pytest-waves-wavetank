# Paths of the reviewer's machine are shortened: W is the folder of this review there, REVIEWER that of all reviews.
# h.py runs the projects; vanish.py and fake.py (with fake5.py) are 1.4 of the block, race.py, sched.py and alone.py 1.5.  f9 is there a clone of 24ee0a0
# with second.patch and third.patch, g4 one that has guard.patch as well, w24 one of 24ee0a0, and me/repl/src-v* have the source of the releases.
"""pyfakefs started by hand by a fixture of a module, with the directory of the project known to it, without its pytest plugin"""
import sys; sys.path.insert(0, "W/me/hide/x")
code = open("W/me/hide/x/fake.py").read().split("jobs = []")[0]
exec(code)
A2 = A.replace('        patcher.fs.create_file(', '        patcher.fs.add_real_directory(os.path.dirname(__file__))\n        patcher.fs.create_file(')
assert A2 != A
FILES = FILES | {"test_a.py": A2}
jobs = []
for what, plugin in {"no plugin of pyfakefs, --capture=sys": ["--capture=sys"], "no plugin of pyfakefs, -s": ["-s"], "no plugin of pyfakefs, capture as usual": [], "its plugin": ["-p", "pyfakefs.pytest_plugin"], "its plugin, -s": ["-p", "pyfakefs.pytest_plugin", "-s"]}.items():
    for py in ("3.11", "3.15"):
        for n in (["-n", "1"], ["-n", "2"]):
            for src in ("none", "0.2.1", "f9") + tuple(sys.argv[1:]):
                waves = [] if src == "none" else ["-p", "pytest_waves.plugin"]
                jobs.append((f"{what} | {py} | {' '.join(n)} | {src.split('/')[-2] if '/' in src else src}", dict(files=FILES, src=src, py=py, args=["-p", "xdist", "-p", "xdist.looponfail", *waves, *plugin, *n], env={"PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1"})))
table(jobs)
