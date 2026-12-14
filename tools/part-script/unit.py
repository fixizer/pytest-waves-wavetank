"""Unit-level checks of tests/mutation_part.py (the module is imported from my copy, unchanged)."""
import importlib.util, os, sys, tempfile, shutil
from pathlib import Path
P = Path("$SP/r696/P")
spec = importlib.util.spec_from_file_location("mutation_part", P / "repo/tests/mutation_part.py")
mp = importlib.util.module_from_spec(spec); spec.loader.exec_module(mp)
S = mp.Sample

def s(t, load=1.0, stalled=10.0, memory=8000, kills=0, space=4000, files=()):
    return S(t, load, stalled, memory, kills, space, tuple(files))

print("== limits and boundaries (_run)")
cases = {
    "clean": [s(0), s(15), s(30)],
    "load 15.99": [s(0), s(15, load=15.99), s(30)],
    "load 16.00": [s(0), s(15, load=16.00), s(30)],
    "load 16.00 only in the first sample (the last of the run before)": [s(0, load=16.0), s(15), s(30)],
    "memory 1024": [s(0), s(15, memory=1024), s(30)],
    "memory 1023": [s(0), s(15, memory=1023), s(30)],
    "space 500": [s(0), s(15, space=500), s(30)],
    "space 499": [s(0), s(15, space=499), s(30)],
    "kills 0->1 at last": [s(0), s(15), s(30, kills=1)],
    "kills 1->1": [s(0, kills=1), s(15, kills=1), s(30, kills=1)],
    "kills 1 in the middle, 0 at both ends (cannot happen: a counter)": [s(0), s(15, kills=1), s(30)],
    "gap 60.0": [s(0), s(60.0), s(75)],
    "gap 60.4": [s(0), s(60.4), s(75)],
    "gap 60.5": [s(0), s(60.5), s(75)],
    "gap 61": [s(0), s(61), s(75)],
    "file in the middle": [s(0), s(15, files=["/tmp/pytest.ini"]), s(30)],
    "file only in the first sample": [s(0, files=["/tmp/pytest.ini"]), s(15), s(30)],
    "stalled 300 s, nothing else": [s(0, stalled=0.0), s(15), s(30, stalled=300.0)],
    "stalled not known": [s(0, stalled=None), s(30, stalled=None)],
    "two samples only (STALE right after a line)": [s(100), s(100.001)],
    "one sample": [s(100)],
    "out of order (later sample appended first)": [s(0), s(15.2), s(15.1), s(30)],
}
for name, samples in cases.items():
    print(f"  {name}:\n      {mp._run(samples)}")

print("== _arguments")
for argv in (
    ["R", "--", "--part", "3/29"],
    ["R", "--nice", "-10", "--cores", "4-7", "--", "--part", "3/29"],
    ["R", "--cores", "0,2", "--nice", "5", "--", "a name with spaces", "--no-waves ignored"],
    ["R", "--state", "after the part was cut off"],
    ["R", "--state"],
    ["R", "--state", "a", "b"],
    ["R"],
    ["R", "--part", "3/29"],
    ["--part", "3/29"],
    [],
    ["R", "--nice", "x", "--", "w"],
    ["R", "--cores", "7-4", "--", "w"],
    ["R", "--cores", "4-", "--", "w"],
    ["R", "--cores", "", "--", "w"],
    ["R", "--nice", "--", "w"],
    ["R", "--nice", "-10", "--"],
    ["R", "--", "--", "x"],
    ["R", "--nice", "-10", "--state", "x"],
    ["R", "--", "--state", "x"],
    ["R", "--cores", "4-7,", "--", "w"],
    ["R", "--cores", "-3", "--", "w"],
):
    try:
        print(f"  {argv!r}\n      -> {mp._arguments(argv)!r}")
    except ValueError as e:
        print(f"  {argv!r}\n      -> ValueError: {e}")

print("== _configuration_files with another directory")
base = P / "unit-tmp"
shutil.rmtree(base, ignore_errors=True)
(base / "above" / "temporary" / "below").mkdir(parents=True)
temporary = base / "above" / "temporary"
print("  nothing:", [f for f in mp._configuration_files(temporary) if str(base) in f])
for name in mp.CONFIGURATION_FILES:
    for where in ("above", "above/temporary", "above/temporary/below"):
        f = base / where / name
        f.write_text("")
        found = [x for x in mp._configuration_files(temporary) if str(base) in x]
        print(f"  {where}/{name}: {'found' if str(f) in found else 'NOT FOUND'}")
        f.unlink()
d = temporary / "pytest.ini"; d.mkdir()
print("  a directory named pytest.ini:", [x for x in mp._configuration_files(temporary) if str(base) in x]); d.rmdir()
l = temporary / "tox.ini"; l.symlink_to(base / "nowhere")
print("  a dangling symlink tox.ini:", [x for x in mp._configuration_files(temporary) if str(base) in x]); l.unlink()
t = base / "target.cfg"; t.write_text(""); l = temporary / "setup.cfg"; l.symlink_to(t)
print("  a symlink setup.cfg to a file:", [x.replace(str(base), "") for x in mp._configuration_files(temporary) if str(base) in x]); l.unlink()
print("  all found above my directory right now:", mp._configuration_files(temporary))
link = base / "linktmp"; link.symlink_to(temporary)
(base / "above" / "pytest.toml").write_text("")
print("  through a symlinked temporary directory (its real parent has pytest.toml):", [x.replace(str(base), "") for x in mp._configuration_files(link) if str(base) in x])
shutil.rmtree(base)

print("== _sample against the machine")
smp = mp._sample(Path(tempfile.gettempdir()))
print("  ", mp._shown(smp))
print("   /proc/loadavg:", open("/proc/loadavg").read().strip())
print("   MemAvailable:", [l.strip() for l in open("/proc/meminfo") if l.startswith("MemAvailable")])
print("   oom_kill:", [l.strip() for l in open("/proc/vmstat") if l.startswith("oom_kill")])
print("   pressure:", open("/proc/pressure/cpu").read().strip().replace("\n", " | "))
st = os.statvfs(tempfile.gettempdir()); print("   statvfs bavail*frsize MB:", st.f_bavail * st.f_frsize / 1048576, " bfree MB:", st.f_bfree * st.f_frsize / 1048576)
os.system("df -m /tmp | tail -1")
print("== _cores"); 
for text in ("4-7", "0,2", "3", "0-0", "1,1,1"):
    print("  ", text, sorted(mp._cores(text)))
print("== _utc", mp._utc(0), mp._utc(1797125510.999))
